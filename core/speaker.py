import subprocess

PIPER = "core/piper/piper.exe"
MODEL = "core/piper/en_US-amy-medium.onnx"


def speak(text: str):
    print("🗣:", text)

    subprocess.run(
        f'echo "{text}" | {PIPER} --model {MODEL} --output_file output.wav',
        shell=True
    )

    subprocess.run("start output.wav", shell=True)