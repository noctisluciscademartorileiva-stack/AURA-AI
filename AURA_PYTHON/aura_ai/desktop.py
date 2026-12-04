"""Windows/macOS/Linux desktop chat for the shared AURA Python core.

Uses only Python's standard library. Run with: python -m aura_ai.desktop
"""
import json
import threading
import urllib.error
import urllib.request

API = "http://127.0.0.1:8765"


def api_request(path, payload=None, timeout=15):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        API + path, data=data,
        headers={"Content-Type": "application/json"} if data is not None else {},
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def available_model_choices(discovery):
    """Only expose auto and validated local GGUF paths as selectable models."""
    choices = ["auto"]
    local = discovery.get("local_gguf", {})
    for item in local.get("data", []):
        path = item.get("path")
        # list_local_gguf() includes only files that passed inspect_gguf().
        if path and path not in choices:
            choices.append(path)
    return choices


def main():
    import tkinter as tk
    from tkinter import messagebox, ttk

    from .android_bridge import start

    start()
    root = tk.Tk()
    root.title("AURA AI")
    root.geometry("900x680")
    root.minsize(640, 480)

    top = ttk.Frame(root, padding=10)
    top.pack(fill="x")
    ttk.Label(top, text="AURA AI", font=("Segoe UI", 20, "bold")).pack(side="left")
    status = tk.StringVar(value="Conectando al núcleo Python…")
    ttk.Label(top, textvariable=status).pack(side="right")

    model_row = ttk.Frame(root, padding=(10, 0, 10, 8))
    model_row.pack(fill="x")
    ttk.Label(model_row, text="Motor / GGUF local:").pack(side="left")
    selected_model = tk.StringVar(value="auto")
    model_box = ttk.Combobox(model_row, textvariable=selected_model, state="readonly", values=["auto"])
    model_box.pack(side="left", fill="x", expand=True, padx=8)
    refresh = ttk.Button(model_row, text="Actualizar modelos")
    refresh.pack(side="right")

    chat = tk.Text(root, wrap="word", state="disabled", font=("Segoe UI", 10))
    chat.pack(fill="both", expand=True, padx=10, pady=4)
    entry_row = ttk.Frame(root, padding=10)
    entry_row.pack(fill="x")
    entry = tk.Text(entry_row, height=4, wrap="word", font=("Segoe UI", 10))
    entry.pack(side="left", fill="x", expand=True)
    send = ttk.Button(entry_row, text="Enviar")
    send.pack(side="right", padx=(8, 0))

    history = []

    def append(who, text):
        chat.configure(state="normal")
        chat.insert("end", who + ": " + text + "\n\n")
        chat.see("end")
        chat.configure(state="disabled")

    def on_ui(callback, *args, **kwargs):
        root.after(0, lambda: callback(*args, **kwargs))

    def load_models():
        status.set("Actualizando catálogo…")
        def worker():
            try:
                discovery = api_request("/v1/models/available")
                choices = available_model_choices(discovery)
                candidates = discovery.get("catalog", [])
                def done():
                    model_box.configure(values=choices)
                    if selected_model.get() not in choices:
                        selected_model.set("auto")
                    status.set("Núcleo conectado · " + str(len(choices) - 1) + " GGUF local(es)")
                    if candidates:
                        append("Sistema", "Candidatos del catálogo (no instalados): " +
                               ", ".join(item.get("name", item.get("id", "?")) for item in candidates))
                on_ui(done)
            except Exception as exc:
                on_ui(status.set, "No se pudo consultar el núcleo: " + str(exc))
        threading.Thread(target=worker, daemon=True).start()

    def send_message():
        prompt = entry.get("1.0", "end").strip()
        if not prompt:
            return
        entry.delete("1.0", "end")
        append("Tú", prompt)
        history.append({"role": "user", "content": prompt})
        send.configure(state="disabled")
        status.set("AURA está respondiendo…")
        payload = {"model": selected_model.get(), "messages": history[-40:]}
        def worker():
            try:
                result = api_request("/v1/chat/completions", payload, timeout=300)
                answer = result["choices"][0]["message"]["content"]
                history.append({"role": "assistant", "content": answer})
                on_ui(append, "AURA", answer)
                on_ui(status.set, "Listo")
            except (urllib.error.URLError, TimeoutError, KeyError, ValueError) as exc:
                on_ui(append, "Error", str(exc))
                on_ui(status.set, "Error de conexión o del motor")
            finally:
                on_ui(send.configure, state="normal")
        threading.Thread(target=worker, daemon=True).start()

    refresh.configure(command=load_models)
    send.configure(command=send_message)
    entry.bind("<Control-Return>", lambda _event: (send_message(), "break")[1])
    root.bind("<Control-l>", lambda _event: (load_models(), "break")[1])
    root.protocol("WM_DELETE_WINDOW", root.destroy)
    append("AURA", "Hola. Esta interfaz usa el mismo núcleo Python que la aplicación Android.")
    load_models()
    root.mainloop()


if __name__ == "__main__":
    main()
