#!/usr/bin/env python3
# голос: Qwen3-TTS-streaming
import soundfile as sf
from qwen_tts import Qwen3TTSModel


class TTS:
    def __init__(self, model_name="Qwen/Qwen3-TTS-12Hz-0.6B-Base"):
        self.model = Qwen3TTSModel.from_pretrained(model_name)

    def stream_clone(self, text, ref_audio, ref_text, language="Russian"):
        # возвращает генератор чанков PCM
        for chunk in self.model.stream_generate_voice_clone(
            text=text,
            language=language,
            ref_audio=ref_audio,
            ref_text=ref_text,
        ):
            yield chunk

    def synth_to_file(self, text, ref_audio, ref_text, out_path, language="Russian"):
        # собираем все чанки в один wav
        chunks = list(self.stream_clone(text, ref_audio, ref_text, language))
        # chunks — список numpy-массивов, склеиваем
        import numpy as np
        audio = np.concatenate(chunks)
        sf.write(out_path, audio, 24000)
        return out_path