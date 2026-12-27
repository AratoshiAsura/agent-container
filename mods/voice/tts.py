#!/usr/bin/env python3
# голос: Qwen3-TTS-streaming
import soundfile as sf
from qwen_tts import Qwen3TTSModel



class TTS:
    def __init__(self, model_name="Qwen/Qwen3-TTS-12Hz-0.6B-Base"):
        self.model = Qwen3TTSModel.from_pretrained(model_name)

    def stream_clone(self, text, ref_audio, ref_text, language="Russian"):
        for chunk in self.model.stream_generate_voice_clone(
            text=text,
            language=language,
            ref_audio=ref_audio,
            ref_text=ref_text,
        ):
            yield chunk

    def synth_to_file(self, text, ref_audio, ref_text, out_path, language="Russian"):
        import numpy as np
        import soundfile as sf

        chunks = list(self.model.stream_generate_voice_clone(
            text=text,
            language=language,
            ref_audio=ref_audio,
            ref_text=ref_text,
            x_vector_only_mode=True
        ))

        audio_parts = []
        sr = 24000
        for item in chunks:
            if isinstance(item, tuple):
                pcm, sr = item
                audio_parts.append(np.asarray(pcm, dtype=np.float32))
            else:
                audio_parts.append(np.asarray(item, dtype=np.float32))

        if not audio_parts:
            raise RuntimeError("stream_generate_voice_clone вернул пустой список")

        audio = np.concatenate(audio_parts)
        sf.write(out_path, audio, sr)
        return out_path