#include <jni.h>
#include "llama.h"
#include <algorithm>
#include <cstdint>
#include <mutex>
#include <string>
#include <thread>
#include <vector>

static std::mutex g_mutex;
static llama_model * g_model = nullptr;
static bool g_backend_ready = false;

extern "C" JNIEXPORT jstring JNICALL
Java_ai_aura_mobile_MainActivity_nativeRuntimeVersion(JNIEnv* env, jobject) {
    return env->NewStringUTF("llama.cpp v1.1.0 · motor GGUF nativo");
}

extern "C" JNIEXPORT jboolean JNICALL
Java_ai_aura_mobile_MainActivity_nativeValidateGguf(JNIEnv* env, jobject, jbyteArray header) {
    if (header == nullptr || env->GetArrayLength(header) < 24) return JNI_FALSE;
    jbyte bytes[24];
    env->GetByteArrayRegion(header, 0, 24, bytes);
    if (env->ExceptionCheck()) return JNI_FALSE;
    if (bytes[0] != 'G' || bytes[1] != 'G' || bytes[2] != 'U' || bytes[3] != 'F') return JNI_FALSE;
    auto read_u32 = [&bytes](int offset) -> uint32_t {
        return (uint32_t)(uint8_t)bytes[offset]
            | ((uint32_t)(uint8_t)bytes[offset + 1] << 8)
            | ((uint32_t)(uint8_t)bytes[offset + 2] << 16)
            | ((uint32_t)(uint8_t)bytes[offset + 3] << 24);
    };
    auto read_u64 = [&bytes](int offset) -> uint64_t {
        uint64_t value = 0;
        for (int i = 0; i < 8; ++i) value |= (uint64_t)(uint8_t)bytes[offset + i] << (8 * i);
        return value;
    };
    const uint32_t version = read_u32(4);
    const uint64_t tensors = read_u64(8);
    const uint64_t metadata = read_u64(16);
    return (version >= 2 && version <= 3 && tensors > 0 && tensors <= 10000000
            && metadata > 0 && metadata <= 1000000) ? JNI_TRUE : JNI_FALSE;
}

extern "C" JNIEXPORT jstring JNICALL
Java_ai_aura_mobile_MainActivity_nativeLoadModel(JNIEnv* env, jobject, jstring path) {
    if (path == nullptr) return env->NewStringUTF("Ruta GGUF vacía.");
    const char * model_path = env->GetStringUTFChars(path, nullptr);
    if (model_path == nullptr) return env->NewStringUTF("No se pudo leer la ruta del modelo.");
    std::lock_guard<std::mutex> lock(g_mutex);
    if (!g_backend_ready) { llama_backend_init(); g_backend_ready = true; }
    llama_model_params params = llama_model_default_params();
    params.n_gpu_layers = 0;
    // Load the candidate first. If it fails, keep the currently working model alive.
    llama_model * candidate = llama_model_load_from_file(model_path, params);
    env->ReleaseStringUTFChars(path, model_path);
    if (!candidate) return env->NewStringUTF("No se pudo cargar el modelo. El modelo anterior permanece activo; comprueba el espacio disponible y que el GGUF sea compatible.");
    llama_model * previous = g_model;
    g_model = candidate;
    if (previous) llama_model_free(previous);
    return env->NewStringUTF("OK");
}

extern "C" JNIEXPORT jstring JNICALL
Java_ai_aura_mobile_MainActivity_nativeGenerate(JNIEnv* env, jobject, jstring prompt_value, jint requested_max_tokens) {
    if (prompt_value == nullptr) return env->NewStringUTF("El mensaje está vacío.");
    const char * prompt_chars = env->GetStringUTFChars(prompt_value, nullptr);
    if (prompt_chars == nullptr) return env->NewStringUTF("No se pudo leer el mensaje.");
    const std::string prompt(prompt_chars);
    env->ReleaseStringUTFChars(prompt_value, prompt_chars);
    std::lock_guard<std::mutex> lock(g_mutex);
    if (!g_model) return env->NewStringUTF("No hay un modelo GGUF cargado.");
    const llama_vocab * vocab = llama_model_get_vocab(g_model);
    const int32_t needed = -llama_tokenize(vocab, prompt.c_str(), (int32_t) prompt.size(), nullptr, 0, true, true);
    const uint32_t trained_context = llama_model_n_ctx_train(g_model);
    if (needed <= 0 || trained_context == 0 || (uint32_t) needed >= trained_context)
        return env->NewStringUTF("El prompt supera la ventana de contexto disponible para este modelo.");
    const int32_t requested = requested_max_tokens <= 0 ? (int32_t) (trained_context - (uint32_t) needed) : (int32_t) requested_max_tokens;
    const int32_t output_budget = std::min(requested, (int32_t) (trained_context - (uint32_t) needed));
    if (output_budget <= 0) return env->NewStringUTF("No queda espacio de contexto para generar una respuesta.");
    std::vector<llama_token> tokens((size_t) needed);
    if (llama_tokenize(vocab, prompt.c_str(), (int32_t) prompt.size(), tokens.data(), needed, true, true) < 0)
        return env->NewStringUTF("No se pudo tokenizar el mensaje.");
    llama_context_params cp = llama_context_default_params();
    cp.n_ctx = std::min(trained_context, (uint32_t) needed + (uint32_t) output_budget);
    cp.n_batch = (uint32_t) needed;
    cp.n_ubatch = (uint32_t) std::min(needed, 256);
    cp.n_threads = std::max(2, (int) std::thread::hardware_concurrency() / 2);
    cp.n_threads_batch = cp.n_threads;
    llama_context * ctx = llama_init_from_model(g_model, cp);
    if (!ctx) return env->NewStringUTF("No se pudo reservar memoria para el contexto. Prueba un GGUF más pequeño.");
    llama_sampler * sampler = llama_sampler_chain_init(llama_sampler_chain_default_params());
    llama_sampler_chain_add(sampler, llama_sampler_init_top_k(40));
    llama_sampler_chain_add(sampler, llama_sampler_init_top_p(0.9f, 1));
    llama_sampler_chain_add(sampler, llama_sampler_init_temp(0.7f));
    llama_sampler_chain_add(sampler, llama_sampler_init_dist(LLAMA_DEFAULT_SEED));
    llama_batch_ext * batch = llama_batch_ext_init(ctx);
    bool ok = batch != nullptr;
    if (ok) {
        for (int32_t i = 0; i < needed; ++i) {
            const int32_t idx = llama_batch_ext_add_token(batch, 0, tokens[(size_t) i]);
            if (idx < 0) { ok = false; break; }
            const llama_pos pos = i;
            llama_batch_ext_set_pos(batch, idx, &pos);
        }
        if (ok) llama_batch_ext_set_output_logits(batch, needed - 1, true);
        if (ok && llama_process(ctx, LLAMA_PROCESS_TYPE_DECODE, batch) != 0) ok = false;
    }
    std::string output;
    if (ok) {
        for (int pos = needed; pos < needed + output_budget; ++pos) {
            const llama_token token = llama_sampler_sample(sampler, ctx, -1);
            llama_sampler_accept(sampler, token);
            if (llama_vocab_is_eog(vocab, token)) break;
            char piece[512];
            const int32_t n = llama_token_to_piece(vocab, token, piece, sizeof(piece), 0, true);
            if (n < 0) break;
            output.append(piece, (size_t) n);
            llama_batch_ext_clear(batch);
            const int32_t idx = llama_batch_ext_add_token(batch, 0, token);
            if (idx < 0) break;
            const llama_pos next_pos = pos;
            llama_batch_ext_set_pos(batch, idx, &next_pos);
            llama_batch_ext_set_output_logits(batch, idx, true);
            if (llama_process(ctx, LLAMA_PROCESS_TYPE_DECODE, batch) != 0) break;
        }
    }
    if (batch) llama_batch_ext_free(batch);
    llama_sampler_free(sampler);
    llama_free(ctx);
    if (!ok) return env->NewStringUTF("Falló la evaluación del modelo GGUF.");
    return env->NewStringUTF(output.c_str());
}
