"""Read aloud (0.8.20; the AI voice 0.8.21; its voice, liveliness, pitch and loudness for each language 0.8.22): a hadith's Arabic and each of its translations, one after another, each
in its own language and with the voice chosen for it in Preferences → Read aloud:

* an AI voice, Piper (core.voices): a neural voice that runs on this computer, offline once downloaded. It reads
  sentence by sentence in a thread of its own; what it makes is played here through Qt Multimedia, so the first
  sentence is heard while the next is being made;
* the computer's own voice, Qt Text to Speech (SAPI / WinRT on Windows, the system voices on macOS,
  speech-dispatcher on Linux), for a language with no AI voice or when Piper cannot run here;
* off: the language is passed over.

One reading at a time in the whole window: a new one stops the one before it. `changed(key, state)` tells the
speaker buttons which card reads: state "loading" (a voice is loading or the first sentence is being made),
"speaking", or "" when it stopped. `at(block)` tells which text of the card is being heard (0.8.23: each text of a
card, and its chain, has a speaker of its own, lit while the card's speaker reads it).
"""

from __future__ import annotations

import queue
import threading
import time

from PySide6.QtCore import QLocale, QObject, Qt, QThread, QTimer, Signal
from PySide6.QtWidgets import QMessageBox, QProgressDialog, QToolButton

from isnady import config
from isnady.core import voices
from isnady.core.i18n import tr

# the language of a text as the computer's voices name it
LANG = {"Arabic": "ar", "Turkish": "tr", "English": "en", "Urdu": "ur", "Bengali": "bn", "Indonesian": "id",
        "Russian": "ru", "French": "fr", "Tamil": "ta", "German": "de", "Persian": "fa", "Spanish": "es",
        # 0.8.24: the interface languages with voices
        "Portuguese": "pt", "Italian": "it", "Dutch": "nl", "Polish": "pl", "Czech": "cs", "Slovak": "sk",
        "Hungarian": "hu", "Romanian": "ro", "Greek": "el", "Ukrainian": "uk", "Serbian": "sr", "Slovenian": "sl",
        "Swedish": "sv", "Danish": "da", "Norwegian": "nb", "Finnish": "fi", "Latvian": "lv", "Vietnamese": "vi",
        "Hindi": "hi", "Chinese": "zh", "Kazakh": "kk", "Swahili": "sw"}

PIPER, SYSTEM, OFF = "piper", "system", "off"


def choice(language: str) -> tuple[str, str, int]:
    """How a language is read: (PIPER, voice, speaker), (SYSTEM, "", 0) or (OFF, "", 0)."""
    try:
        value = str(config.get(f"voice.{language}"))
    except KeyError:                          # a language with no setting of its own: the computer's voice
        return SYSTEM, "", 0
    if value in (OFF, SYSTEM):
        return value, "", 0
    key, speaker = voices.split(value)
    if not voices.available():
        return SYSTEM, "", 0
    # a woman's or a man's voice asked for in Preferences → Read aloud (0.8.25): the language's voice of that kind,
    # when Piper has one and the chosen voice is not
    want = gender_wanted()
    if want and voices.speakers(key) == 1 and voices.gender(key) != want:
        other = voices.by_gender(language, want)
        if other:
            return PIPER, other, 0
    return PIPER, key, speaker


def gender_wanted() -> str:
    """"F" (voice.gender woman), "M" (man) or "" (each language's own voice), as core.voices.gender tells a voice."""
    try:
        value = str(config.get("voice.gender") or "")
    except KeyError:
        return ""
    return {"woman": "F", "man": "M"}.get(value, "")


def rate(language: str) -> float:
    return _number(f"voice.{language}.rate", 1.0)


def _number(key: str, fallback: float) -> float:
    try:
        return float(config.get(key))
    except (KeyError, TypeError, ValueError):
        return fallback


def style(language: str) -> dict:
    """How a language reads besides its voice (0.8.22): pace, liveliness, pitch, loudness."""
    try:
        expression = str(config.get(f"voice.{language}.expression")) or "natural"
    except KeyError:
        expression = "natural"
    return {"rate": rate(language), "expression": expression, "pitch": _number(f"voice.{language}.pitch", 0.0),
            "volume": _number(f"voice.{language}.volume", 1.0)}


class _Maker(threading.Thread):
    """Makes the sound of the Piper parts of a reading, in order: puts (part, sample rate, bytes) for each sentence,
    (part, None, None) when a part is done, ("error", text) on a failure."""

    def __init__(self, parts: list[dict], out: queue.Queue, stop: threading.Event) -> None:
        super().__init__(daemon=True)
        self.parts, self.out, self.stop = parts, out, stop

    def run(self) -> None:
        for n, part in enumerate(self.parts):
            if self.stop.is_set():
                return
            if part["engine"] != PIPER:
                continue
            try:
                for rate_hz, pcm in voices.synthesize(part["voice"], part["text"], part["speaker"], part["rate"],
                                                      cancelled=self.stop.is_set, expression=part["expression"],
                                                      pitch=part["pitch"], volume=part["volume"],
                                                      sentence_pause=part["sentence_pause"]):
                    if self.stop.is_set():
                        return
                    self.out.put((n, rate_hz, pcm))
            except Exception as exc:                # a voice file that does not load, onnxruntime …
                self.out.put(("error", f"{tr(part['language'])}: {exc}"))
            self.out.put((n, None, None))


class Voice(QObject):
    """The one reader of the window."""

    changed = Signal(object, str)           # key of the card reading (None: nobody), state "loading" | "speaking" | ""
    failed = Signal(str)                    # a reading that broke off, in the reader's words
    at = Signal(object)                     # the block (a text of the card, or its chain) being heard; None: none

    def __init__(self) -> None:
        super().__init__()
        self._tts = None
        self._tts_failed = False
        self._key = None
        self._block = None
        self._parts: list[dict] = []
        self._at = 0                       # the part being heard
        self._done: set[int] = set()       # Piper parts fully made
        self._pcm: dict[int, bytearray] = {}
        self._rate_hz: dict[int, int] = {}
        self._sink = None
        self._io = None
        self._sink_rate, self._written, self._last_write = 22050, 0, 0.0
        self._wait_until = 0.0             # the pause between two parts
        self._system_speaking = False
        self._stop = threading.Event()
        self._queue: queue.Queue = queue.Queue()
        self._timer = QTimer(self)
        self._timer.setInterval(15)
        self._timer.timeout.connect(self._pump)

    # ------------------------------------------------------------ what the window asks
    @property
    def key(self):
        return self._key

    @property
    def block(self):
        return self._block

    def _tell_block(self) -> None:
        block = self._parts[self._at].get("block") if self._key is not None and self._at < len(self._parts) else None
        if block != self._block:
            self._block = block
            self.at.emit(block)

    def plan(self, texts: list[tuple]) -> tuple[list[dict], list[str]]:
        """The parts a reading would have, and the AI voices it needs that are not downloaded yet. Each text is
        (language, text) or (language, text, block): the block lit while it is heard."""
        parts, missing = [], []
        expand = str(config.get("voice.expand")) != "off"
        own = voices.words(config.get("voice.words"))
        pause = _number("voice.sentence_pause", 0.0)
        for item in texts:
            language, text = item[0], item[1]
            block = item[2] if len(item) > 2 else None
            engine, key, speaker = choice(language)
            text = voices.prepare(language, text or "", expand=expand, own=own)
            if engine == OFF or not text:
                continue
            if engine == PIPER and not voices.installed(key):
                missing.append(key)
            parts.append({"language": language, "text": text, "engine": engine, "voice": key, "speaker": speaker,
                          "sentence_pause": pause, "block": block, **style(language)})
        return parts, list(dict.fromkeys(missing))

    def read(self, key, texts: list[tuple], fallback: bool = False) -> str | None:
        """Read the (language, text) pairs in turn. fallback: an AI voice not downloaded reads with the computer's
        voice instead. Returns what keeps it from reading, in the reader's words, or None."""
        self.stop()
        parts, missing = self.plan(texts)
        for part in parts:
            if part["engine"] == PIPER and part["voice"] in missing:
                part["engine"] = SYSTEM if fallback else OFF
        for part in parts:
            if part["engine"] == SYSTEM and not self._system_has(part["language"]):
                part["engine"] = OFF
        skipped = [p["language"] for p in parts if p["engine"] == OFF]
        parts = [p for p in parts if p["engine"] != OFF]
        if not parts:
            if not texts:
                return None
            if self._engine() is None:
                return tr("This computer has no voice of its own to read aloud with, and no AI voice is chosen for "
                          "these languages. Preferences → Read aloud downloads one.")
            names = ", ".join(dict.fromkeys(tr(lang) for lang in (skipped or [t[0] for t in texts])))
            return tr("This computer has no voice for {language}.", language=names)
        if any(p["engine"] == PIPER for p in parts) and not self._audio_ok():
            return tr("No sound device was found to play the voice on.")
        self._parts, self._key, self._at = parts, key, 0
        self._done, self._pcm, self._rate_hz = set(), {}, {}
        self._stop = threading.Event()
        self._queue = queue.Queue()
        self._wait_until = 0.0
        if any(p["engine"] == PIPER for p in parts):
            _Maker(parts, self._queue, self._stop).start()
        self.changed.emit(key, "loading")
        self._timer.start()
        self._start_part()
        return None

    def stop(self) -> None:
        self._stop.set()
        self._timer.stop()
        was = self._key
        self._key = None
        self._parts = []
        self._close_sink()
        if self._tts is not None and self._system_speaking:
            self._system_speaking = False
            self._tts.stop()
        if self._block is not None:
            self._block = None
            self.at.emit(None)
        if was is not None:
            self.changed.emit(None, "")

    # ------------------------------------------------------------ the parts, one after another
    def _start_part(self) -> None:
        if self._key is None or self._at >= len(self._parts):
            return
        part = self._parts[self._at]
        if part["engine"] == SYSTEM:
            tts = self._engine()
            if tts is None:
                self._next_part()
                return
            tts.setLocale(QLocale(LANG.get(part["language"], "en")))
            self._system_gender(tts)
            tts.setRate(max(-1.0, min(1.0, part["rate"] - 1.0)))
            tts.setPitch(max(-1.0, min(1.0, part["pitch"] / 6)))
            tts.setVolume(max(0.0, min(1.0, part["volume"] / 1.5)))
            self._system_speaking = True
            self.changed.emit(self._key, "speaking")
            self._tell_block()
            tts.say(part["text"])

    def _next_part(self) -> None:
        if self._key is None:
            return
        self._close_sink()
        self._pcm.pop(self._at, None)
        self._at += 1
        if self._at >= len(self._parts):
            self.stop()
            return
        self._wait_until = time.monotonic() + float(config.get("voice.pause") or 0)

    def _pump(self) -> None:
        """Every few milliseconds: take what the maker made, feed the sound device, move on when a part is heard."""
        if self._key is None:
            return
        while True:
            try:
                item = self._queue.get_nowait()
            except queue.Empty:
                break
            if item[0] == "error":
                self.failed.emit(item[1])
                continue
            n, rate_hz, pcm = item
            if rate_hz is None:
                self._done.add(n)
            else:
                self._rate_hz[n] = rate_hz
                self._pcm.setdefault(n, bytearray()).extend(pcm)
        if self._at >= len(self._parts) or time.monotonic() < self._wait_until:
            return
        part = self._parts[self._at]
        if part["engine"] == SYSTEM:
            if not self._system_speaking:
                self._start_part()
            return
        buf = self._pcm.get(self._at)
        if self._sink is None:
            if buf:
                self._open_sink(self._rate_hz[self._at])
            elif self._at in self._done:          # a part that made nothing (an error, or nothing to read)
                self._next_part()
            return
        if buf:
            free = self._sink.bytesFree()
            piece = bytes(buf[:free - free % 2])
            if piece:
                written = self._io.write(piece)
                if written > 0:
                    del buf[:written]
                    self._written += written
                    self._last_write = time.monotonic()
        if not buf and self._at in self._done:
            # heard to the end: the device has played all that was written (an idle device says so on some
            # systems; PulseAudio stays active, so the time played is what tells), or it has had nothing for longer
            # than its buffer lasts
            from PySide6.QtMultimedia import QAudio

            heard = self._sink.processedUSecs() >= self._written * 1_000_000 // (2 * self._sink_rate) - 40_000
            drained = time.monotonic() - self._last_write > 0.5 + self._sink.bufferSize() / (2 * self._sink_rate)
            if heard or drained or self._sink.state() in (QAudio.State.IdleState, QAudio.State.StoppedState):
                self._next_part()

    # ------------------------------------------------------------ the sound device (Piper)
    @staticmethod
    def _audio_ok() -> bool:
        try:
            from PySide6.QtMultimedia import QMediaDevices

            return not QMediaDevices.defaultAudioOutput().isNull()
        except Exception:
            return False

    def _open_sink(self, rate_hz: int) -> None:
        from PySide6.QtMultimedia import QAudioFormat, QAudioSink, QMediaDevices

        fmt = QAudioFormat()
        fmt.setSampleRate(rate_hz)
        fmt.setChannelCount(1)
        fmt.setSampleFormat(QAudioFormat.SampleFormat.Int16)
        self._sink = QAudioSink(QMediaDevices.defaultAudioOutput(), fmt, self)
        # two seconds of 16-bit sound (half a second before 2026-12-15: a page drawn while it read emptied it, and
        # the voice stuttered)
        self._sink.setBufferSize(rate_hz * 4)
        self._io = self._sink.start()
        self._sink_rate, self._written, self._last_write = rate_hz, 0, time.monotonic()
        if self._io is None:
            self._close_sink()
            self.failed.emit(tr("No sound device was found to play the voice on."))
            self.stop()
            return
        self.changed.emit(self._key, "speaking")
        self._tell_block()

    def _close_sink(self) -> None:
        if self._sink is not None:
            self._sink.stop()
            self._sink.deleteLater()
        self._sink = None
        self._io = None

    # ------------------------------------------------------------ the computer's own voice
    def _engine(self):
        if self._tts is None and not self._tts_failed:
            try:
                from PySide6.QtTextToSpeech import QTextToSpeech

                tts = QTextToSpeech(self)
                if tts.state() == QTextToSpeech.State.Error:
                    self._tts_failed = True
                    tts.deleteLater()
                else:
                    tts.stateChanged.connect(self._tts_state)
                    self._tts = tts
            except Exception:                  # no Qt Text to Speech in this PySide6, or no engine at all
                self._tts_failed = True
        return self._tts

    @staticmethod
    def _system_gender(tts) -> None:
        """The computer's voice of the gender asked for (0.8.25), when the computer has one for this language."""
        want = gender_wanted()
        if not want:
            return
        try:
            from PySide6.QtTextToSpeech import QVoice

            kind = QVoice.Gender.Female if want == "F" else QVoice.Gender.Male
            match = [v for v in tts.availableVoices() if v.gender() == kind]
            if match and tts.voice().gender() != kind:
                tts.setVoice(match[0])
        except Exception:  # noqa: BLE001 — an engine that does not tell its voices' gender reads with its own
            pass

    def _system_has(self, language: str) -> bool:
        tts = self._engine()
        code = LANG.get(language)
        if tts is None or not code:
            return False
        # the computer's languages asked once: Preferences asked for each of 34 languages, 2–3 s (2026-12-17)
        if getattr(self, "_locales", None) is None:
            self._locales = {loc.language() for loc in tts.availableLocales()}
        return QLocale(code).language() in self._locales

    def system_has(self, language: str) -> bool:
        return self._system_has(language)

    def _tts_state(self, state) -> None:
        from PySide6.QtTextToSpeech import QTextToSpeech

        if self._system_speaking and state in (QTextToSpeech.State.Ready, QTextToSpeech.State.Error):
            # the next part after the event loop turns once more: speech-dispatcher drops a say() made from inside
            # its own state change (why 0.8.20 read the Arabic and nothing after it)
            self._system_speaking = False
            QTimer.singleShot(0, self._next_part)


_VOICE: Voice | None = None


def voice() -> Voice:
    global _VOICE
    if _VOICE is None:
        _VOICE = Voice()
    return _VOICE


# ------------------------------------------------------------ downloads, with a progress window
class _Downloader(QThread):
    progress = Signal(object, object)      # bytes done of all, total (Python ints: more than 2 GB fits)
    done = Signal(str)                     # "" or what went wrong

    def __init__(self, keys: list[str]) -> None:
        super().__init__()
        self.keys = keys
        self.cancel = False

    def run(self) -> None:
        voices.refresh()
        cat = voices.catalog()
        total = sum(cat[k][5] for k in self.keys if k in cat) or 1
        before = 0
        try:
            for key in self.keys:
                voices.download(key, lambda d, _t, b=before: self.progress.emit(b + d, total),
                                cancelled=lambda: self.cancel)
                before += cat[key][5] if key in cat else 0
        except voices.VoiceError as exc:
            self.done.emit("" if self.cancel else str(exc))
            return
        self.done.emit("")


def language_names(keys) -> str:
    cat = voices.catalog()
    return ", ".join(dict.fromkeys(tr(cat[k][0]) if k in cat else k for k in keys))


def download(parent, keys: list[str]) -> bool:
    """Download AI voices with a window that shows how far it is; True when all came."""
    keys = [k for k in dict.fromkeys(keys) if not voices.installed(k)]
    if not keys:
        return True
    names = language_names(keys)
    size = voices.megabytes(voices.download_size(keys))
    dialog = QProgressDialog(tr("Downloading the AI voice for {languages} ({size})…", languages=names, size=size),
                             tr("Cancel"), 0, 1000, parent)
    dialog.setWindowTitle(tr("Read aloud"))
    dialog.setWindowModality(Qt.WindowModality.WindowModal)
    dialog.setMinimumDuration(0)
    dialog.setAutoClose(False)
    dialog.setAutoReset(False)
    dialog.setMinimumWidth(460)
    worker = _Downloader(keys)
    outcome = {"error": ""}

    def moved(done, total) -> None:
        dialog.setValue(int(1000 * done / max(total, 1)))
        dialog.setLabelText(tr("Downloading the AI voice for {languages}: {done} of {size}", languages=names,
                               done=voices.megabytes(done), size=size))

    def finished(error: str) -> None:
        outcome["error"] = error
        dialog.reset()
        dialog.close()

    worker.progress.connect(moved)
    worker.done.connect(finished)
    dialog.canceled.connect(lambda: setattr(worker, "cancel", True))
    worker.start()
    dialog.exec()
    worker.cancel = worker.cancel or dialog.wasCanceled()
    worker.wait()
    if outcome["error"]:
        QMessageBox.warning(parent, tr("Read aloud"),
                            tr("The voice could not be downloaded: {error}\nCheck the connection and try again.",
                               error=outcome["error"]))
        return False
    return all(voices.installed(k) for k in keys)


def listen(parent, key, texts: list[tuple]) -> None:
    """A speaker button: read the texts; the same button again, or another, stops it. An AI voice not downloaded
    yet is offered once: download it, or read this time with the computer's own voice."""
    v = voice()
    if v.key == key:
        v.stop()
        return
    _parts, missing = v.plan(texts)
    fallback = False
    if missing:
        box = QMessageBox(parent)
        box.setWindowTitle(tr("Read aloud"))
        box.setIcon(QMessageBox.Icon.Question)
        box.setText(tr("The AI voice for {languages} is not on this computer yet.", languages=language_names(missing)))
        box.setInformativeText(tr("It is downloaded once ({size}) and then reads with no connection. Preferences → "
                                  "Read aloud chooses another voice for each language, or none.",
                                  size=voices.megabytes(voices.download_size(missing))))
        get = box.addButton(tr("Download and read"), QMessageBox.ButtonRole.AcceptRole)
        system = box.addButton(tr("Read with the computer's voice"), QMessageBox.ButtonRole.ActionRole)
        box.addButton(QMessageBox.StandardButton.Cancel)
        box.setDefaultButton(get)
        box.exec()
        clicked = box.clickedButton()
        if clicked is get:
            fallback = not download(parent, missing)     # what did not come reads with the computer's voice
        elif clicked is system:
            fallback = True
        else:
            return
    if not getattr(v, "_told", False):
        v._told = True
        v.failed.connect(lambda text: QMessageBox.warning(parent.window() if parent else None, tr("Read aloud"), text))
    problem = v.read(key, texts, fallback=fallback)
    if problem:
        QMessageBox.information(parent, tr("Read aloud"), problem)


class SpeakerButton(QToolButton):
    """A speaker (0.8.21, in place of the word Listen): the card's reads the whole card; 0.8.23 one more for its
    chain (with a word beside it, `label`) and one over each text. While it reads — or while the card's speaker reads
    its text — its waves move; a click stops it. Drawn here in the colours of the theme, so it is sharp at every
    size. tip: what it reads, said when it is still."""

    def __init__(self, key, on_click, parent=None, label: str = "", tip: str = "", small: bool = False) -> None:
        super().__init__(parent)
        self.key = key
        self._label = label
        self._tip = tip
        self._small = small
        self._state = ""
        self._phase = 0.0
        self.setObjectName("Speaker")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAutoRaise(True)
        side = 26 if small else 30
        if label:
            from PySide6.QtGui import QFontMetrics

            self.setFixedSize(side + 6 + QFontMetrics(self.font()).horizontalAdvance(label) + 12, side)
        else:
            self.setFixedSize(side, side)
        self.clicked.connect(on_click)
        self._anim = QTimer(self)
        self._anim.setInterval(60)
        self._anim.timeout.connect(self._tick)
        voice().changed.connect(self._changed)
        voice().at.connect(self._at)
        self._changed(voice().key, "speaking" if voice().key == key else "")

    def _changed(self, key, state) -> None:
        try:
            mine = state if key == self.key else ""
        except RuntimeError:                 # deleted with its card
            return
        lit = "speaking" if voice().key is not None and voice().block == self.key else ""
        self._state = mine or lit
        if self._state:
            self._anim.start()
        else:
            self._anim.stop()
        self.setToolTip(tr("Stop reading") if self._state else self._tip or (
            tr("Read this hadith aloud: the Arabic and each translation in its own language") + "\n"
            + tr("The voice of each language: Preferences → Read aloud")))
        self.update()

    def _at(self, block) -> None:
        try:
            self._changed(voice().key, "speaking" if voice().key is not None else "")
        except RuntimeError:
            return
        if block is not None and block == self.key and self.isVisible() \
                and str(config.get("voice.card.follow")) != "off":
            # the text being heard brought into view (voice.card.follow), from the page that holds it
            from PySide6.QtWidgets import QScrollArea

            w = self.parentWidget()
            while w is not None and not isinstance(w, QScrollArea):
                w = w.parentWidget()
            if w is not None:
                w.ensureWidgetVisible(self, 0, 140)

    def _tick(self) -> None:
        self._phase = (self._phase + 0.12) % 1.0
        self.update()

    def paintEvent(self, _event) -> None:  # noqa: N802
        from PySide6.QtCore import QPointF, QRectF
        from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen

        from isnady.gui import theme

        t = theme.current()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        active = bool(self._state)
        hover = self.underMouse()
        ink = QColor(t.lapis if (active or hover) else t.muted)
        side = self.height()
        if self._label:
            # a pill: the speaker and its word ("Chain")
            p.setPen(QPen(QColor(t.lapis if (active or hover) else t.border), 1))
            p.setBrush(QColor(t.lapis_soft) if (active or hover) else Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(QRectF(0.5, 0.5, self.width() - 1, side - 1), side / 2, side / 2)
            p.setPen(ink)
            p.drawText(QRectF(side + 2, 0, self.width() - side - 8, side),
                       int(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft), self._label)
        elif active or hover:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(t.lapis_soft))
            p.drawEllipse(QRectF(1, 1, side - 2, side - 2))
        if side != 30:
            p.translate(0, (side - 30) / 2)
        # the speaker: a small box and its cone
        body = QPainterPath()
        body.moveTo(QPointF(7.5, 12.5))
        body.lineTo(QPointF(10.5, 12.5))
        body.lineTo(QPointF(14.5, 8.8))
        body.lineTo(QPointF(14.5, 21.2))
        body.lineTo(QPointF(10.5, 17.5))
        body.lineTo(QPointF(7.5, 17.5))
        body.closeSubpath()
        p.setPen(QPen(ink, 1.4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        p.setBrush(ink)
        p.drawPath(body)
        # the waves: still when idle; while it reads they light up one after another
        p.setBrush(Qt.BrushStyle.NoBrush)
        for n, r in enumerate((4.2, 7.4)):
            colour = QColor(ink)
            if active:
                lit = (self._phase * 2 - n) % 2
                colour.setAlphaF(0.35 + 0.65 * max(0.0, 1 - abs(lit - 0.5) * 1.6))
            p.setPen(QPen(colour, 1.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawArc(QRectF(14.5 - r + 1.5, 15 - r, 2 * r, 2 * r), -50 * 16, 100 * 16)
        p.end()

    def enterEvent(self, event) -> None:  # noqa: N802
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:  # noqa: N802
        self.update()
        super().leaveEvent(event)
