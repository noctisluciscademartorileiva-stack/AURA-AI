#include <jni.h>
#include <cstdint>

extern "C" JNIEXPORT jstring JNICALL
Java_ai_aura_mobile_MainActivity_nativeRuntimeVersion(JNIEnv* env, jobject) {
    return env->NewStringUTF("llama.cpp v1.1.0 · Android NDK · ARM64");
}

extern "C" JNIEXPORT jboolean JNICALL
Java_ai_aura_mobile_MainActivity_nativeValidateGguf(JNIEnv* env, jobject, jbyteArray header) {
    if (header == nullptr || env->GetArrayLength(header) < 4) return JNI_FALSE;
    jbyte bytes[4];
    env->GetByteArrayRegion(header, 0, 4, bytes);
    return (bytes[0] == 'G' && bytes[1] == 'G' && bytes[2] == 'U' && bytes[3] == 'F') ? JNI_TRUE : JNI_FALSE;
}
