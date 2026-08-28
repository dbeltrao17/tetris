import io
import math
import struct
import wave
import pygame

class SoundEngine:
    def __init__(self):
        self.enabled = True
        self.music_enabled = True
        self.mixer_ready = False
        self.sounds = {}
        self.bgm_sound = None
        self.bgm_channel = None

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            self.mixer_ready = True
            self.bgm_channel = pygame.mixer.Channel(0)
            self.sfx_channel = pygame.mixer.Channel(1)
            self._generate_all_sfx()
            self._generate_bgm()
        except Exception as e:
            print(f"[Aviso] Áudio desativado ou erro no mixer: {e}")
            self.mixer_ready = False

    def _create_wav_sound(self, samples, framerate=44100):
        """Converte lista de inteiros de 16-bit (-32768 a 32767) para pygame.mixer.Sound."""
        buf = io.BytesIO()
        with wave.open(buf, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(framerate)
            # Clamp samples
            clamped = [max(-32767, min(32767, int(s))) for s in samples]
            wf.writeframes(struct.pack('<' + 'h' * len(clamped), *clamped))
        buf.seek(0)
        return pygame.mixer.Sound(buf)

    def _generate_all_sfx(self):
        """Gera todos os efeitos sonoros procedurais."""
        rate = 44100

        # 1. Move Sound (Blip curto)
        samples = []
        n = int(rate * 0.035)
        for i in range(n):
            t = i / rate
            env = 1.0 - (i / n)
            val = math.sin(2 * math.pi * 520 * t) * env * 0.25
            samples.append(int(val * 32767))
        self.sounds['move'] = self._create_wav_sound(samples)

        # 2. Rotate Sound (Sweep rápido)
        samples = []
        n = int(rate * 0.06)
        for i in range(n):
            t = i / rate
            env = math.sin(math.pi * (i / n))
            freq = 400 + (600 * (i / n))
            val = (1.0 if math.sin(2 * math.pi * freq * t) > 0 else -1.0) * env * 0.2
            samples.append(int(val * 32767))
        self.sounds['rotate'] = self._create_wav_sound(samples)

        # 3. Soft Drop / Touch Sound
        samples = []
        n = int(rate * 0.05)
        for i in range(n):
            t = i / rate
            env = math.exp(-t * 30)
            freq = 220 - (100 * (i / n))
            val = math.sin(2 * math.pi * freq * t) * env * 0.35
            samples.append(int(val * 32767))
        self.sounds['drop'] = self._create_wav_sound(samples)

        # 4. Hard Drop (Impacto forte e ressonante)
        samples = []
        n = int(rate * 0.12)
        for i in range(n):
            t = i / rate
            env = math.exp(-t * 25)
            freq = 300 - (200 * (i / n))
            noise = ((i * 1103515245 + 12345) % 65536 / 32768.0 - 1.0) * 0.2 * math.exp(-t * 60)
            val = (math.sin(2 * math.pi * freq * t) * 0.5 + noise) * env * 0.5
            samples.append(int(val * 32767))
        self.sounds['hard_drop'] = self._create_wav_sound(samples)

        # 5. Hold Sound
        samples = []
        n = int(rate * 0.08)
        for i in range(n):
            t = i / rate
            env = math.sin(math.pi * (i / n))
            freq = 440 + 220 * (i / n)
            val = math.sin(2 * math.pi * freq * t) * env * 0.3
            samples.append(int(val * 32767))
        self.sounds['hold'] = self._create_wav_sound(samples)

        # 6. Line Clear (Acorde brilhante ascendente)
        samples = []
        notes = [523.25, 659.25, 783.99] # C5, E5, G5
        dur = 0.06
        for note in notes:
            n_sub = int(rate * dur)
            for i in range(n_sub):
                t = i / rate
                env = 1.0 - (i / n_sub) * 0.7
                s1 = math.sin(2 * math.pi * note * t)
                val = (0.35 if s1 > 0 else -0.35) * env * 0.35
                samples.append(int(val * 32767))
        self.sounds['line_clear'] = self._create_wav_sound(samples)

        # 7. Tetris (4 Linhas - Fanfarra especial)
        samples = []
        tetris_notes = [(523.25, 0.07), (659.25, 0.07), (783.99, 0.07), (1046.50, 0.25)]
        for note, dur in tetris_notes:
            n_sub = int(rate * dur)
            for i in range(n_sub):
                t = i / rate
                env = 1.0 - (i / n_sub) * 0.4
                val = (math.sin(2 * math.pi * note * t) * 0.6 +
                       math.sin(2 * math.pi * (note * 2) * t) * 0.2) * env * 0.4
                samples.append(int(val * 32767))
        self.sounds['tetris'] = self._create_wav_sound(samples)

        # 8. Level Up
        samples = []
        lvl_notes = [(440, 0.06), (554.37, 0.06), (659.25, 0.06), (880, 0.18)]
        for note, dur in lvl_notes:
            n_sub = int(rate * dur)
            for i in range(n_sub):
                t = i / rate
                env = 1.0 - (i / n_sub) * 0.3
                val = math.sin(2 * math.pi * note * t) * env * 0.35
                samples.append(int(val * 32767))
        self.sounds['level_up'] = self._create_wav_sound(samples)

        # 9. Game Over (Jingle retro descendente)
        samples = []
        go_notes = [(523.25, 0.12), (466.16, 0.12), (415.30, 0.15), (369.99, 0.30)]
        for note, dur in go_notes:
            n_sub = int(rate * dur)
            for i in range(n_sub):
                t = i / rate
                env = math.exp(-t * 4)
                val = (1.0 if math.sin(2 * math.pi * note * t) > 0 else -1.0) * env * 0.3
                samples.append(int(val * 32767))
        self.sounds['game_over'] = self._create_wav_sound(samples)

    def _generate_bgm(self):
        """Gera a melodia clássica de Tetris (Korobeiniki) em 8-bit chiptune."""
        rate = 44100
        bpm = 140
        beat_dur = 60.0 / bpm

        # Notas em Hz
        N = {
            'E5': 659.25, 'B4': 493.88, 'C5': 523.25, 'D5': 587.33,
            'A4': 440.00, 'G#4': 415.30, 'F5': 698.46, 'E4': 329.63,
            'A3': 220.00, 'D4': 293.66, 'G4': 392.00, 'C4': 261.63,
            'F4': 349.23, 'B3': 246.94, 'G#3': 207.65, 'REST': 0
        }

        # Melodia (Nota, duração em batidas)
        melody = [
            ('E5', 1.0), ('B4', 0.5), ('C5', 0.5), ('D5', 1.0), ('C5', 0.5), ('B4', 0.5),
            ('A4', 1.0), ('A4', 0.5), ('C5', 0.5), ('E5', 1.0), ('D5', 0.5), ('C5', 0.5),
            ('B4', 1.5), ('C5', 0.5), ('D5', 1.0), ('E5', 1.0),
            ('C5', 1.0), ('A4', 1.0), ('A4', 1.5), ('REST', 0.5),

            ('D5', 1.0), ('F5', 0.5), ('A4', 0.5), ('G4', 0.5), ('F5', 0.5), ('E5', 1.0),
            ('C5', 0.5), ('E5', 0.5), ('D5', 1.0), ('C5', 0.5), ('B4', 0.5),
            ('B4', 0.5), ('C5', 0.5), ('D5', 1.0), ('E5', 1.0),
            ('C5', 1.0), ('A4', 1.0), ('A4', 1.5), ('REST', 0.5),
        ]

        total_samples = []
        
        for note, beats in melody:
            dur = beats * beat_dur
            n_samples = int(rate * dur)
            freq = N.get(note, 0)
            
            for i in range(n_samples):
                t = i / rate
                att = min(1.0, i / (rate * 0.015))
                rel = max(0.0, 1.0 - (i / n_samples) * 0.15)
                env = att * rel
                
                if freq > 0:
                    s1 = math.sin(2 * math.pi * freq * t)
                    v_lead = (0.22 if s1 > 0 else -0.22) * env
                    v_sub = math.sin(2 * math.pi * (freq * 0.5) * t) * 0.08 * env
                    val = v_lead + v_sub
                else:
                    val = 0.0
                total_samples.append(val)

        int_samples = [int(s * 32767 * 0.45) for s in total_samples]
        self.bgm_sound = self._create_wav_sound(int_samples)
        if self.bgm_sound:
            self.bgm_sound.set_volume(0.35)

    def play(self, sound_name):
        """Reproduz um efeito sonoro pelo nome."""
        if not self.enabled or not self.mixer_ready:
            return
        snd = self.sounds.get(sound_name)
        if snd:
            try:
                snd.play()
            except Exception:
                pass

    def start_bgm(self):
        """Inicia a música de fundo em loop."""
        if not self.music_enabled or not self.mixer_ready or not self.bgm_sound:
            return
        try:
            if not self.bgm_channel.get_busy():
                self.bgm_channel.play(self.bgm_sound, loops=-1)
        except Exception:
            pass

    def stop_bgm(self):
        """Pára a música de fundo."""
        if self.mixer_ready and self.bgm_channel:
            try:
                self.bgm_channel.stop()
            except Exception:
                pass

    def toggle_mute(self):
        """Alterna entre mudo e com som."""
        self.enabled = not self.enabled
        self.music_enabled = self.enabled
        if not self.enabled:
            self.stop_bgm()
        else:
            self.start_bgm()
        return self.enabled
