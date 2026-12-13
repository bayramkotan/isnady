"""Reading a hadith aloud (0.8.20, as isnady-mobile 0.4.6): the Arabic and each translation in its own language, one
after another, with the computer's own voice — Qt Text to Speech (SAPI / WinRT on Windows, AVSpeechSynthesizer on
macOS, speech-dispatcher on Linux). That is the one engine for now; an AI voice is meant to come beside it, with the
same read and stop.
"""

from __future__ import annotations

from PySide6.QtCore import QLocale, QObject, Signal

from isnady.core.i18n import tr

# the language of a text as the voices name it
LANG = {"Arabic": "ar", "Turkish": "tr", "English": "en", "Urdu": "ur", "Bengali": "bn", "Indonesian": "id",
        "Russian": "ru", "French": "fr", "Tamil": "ta", "German": "de", "Persian": "fa", "Spanish": "es"}


class Voice(QObject):
    """One voice for the whole window: a new read stops the one before it. `changed` tells which card reads (its
    key) or None when the voice stops."""

    changed = Signal(object)

    def __init__(self) -> None:
        super().__init__()
        self._tts = None
        self._failed = False
        self._queue: list[tuple[str, str]] = []
        self._key = None
        self._speaking = False

    def _engine(self):
        if self._tts is None and not self._failed:
            try:
                from PySide6.QtTextToSpeech import QTextToSpeech

                tts = QTextToSpeech(self)
                if tts.state() == QTextToSpeech.State.Error:
                    self._failed = True
                    tts.deleteLater()
                else:
                    tts.stateChanged.connect(self._state)
                    self._tts = tts
            except Exception:  # no Qt Text to Speech in this PySide6, or no engine at all
                self._failed = True
        return self._tts

    @property
    def key(self):
        return self._key

    def has_language(self, language: str) -> bool:
        tts = self._engine()
        code = LANG.get(language)
        if tts is None or not code:
            return False
        want = QLocale(code).language()
        return any(loc.language() == want for loc in tts.availableLocales())

    def read(self, key, texts: list[tuple[str, str]]) -> str | None:
        """Reads the (language, text) pairs in turn; returns what keeps it from reading, in the reader's words, or
        None. A language the computer has no voice for is passed over; when none has one, nothing is read."""
        self.stop()
        if self._engine() is None:
            return tr("This computer has no voice to read aloud with. On Linux, install speech-dispatcher with "
                      "espeak-ng and start isnady again.")
        usable = [(lang, text) for lang, text in texts if text.strip() and self.has_language(lang)]
        if not usable:
            missing = ", ".join(dict.fromkeys(tr(lang) for lang, _ in texts))
            return tr("This computer has no voice for {language}.", language=missing)
        self._queue = usable
        self._key = key
        self.changed.emit(key)
        self._next()
        return None

    def _next(self) -> None:
        if not self._queue:
            self._finish()
            return
        lang, text = self._queue.pop(0)
        tts = self._tts
        tts.setLocale(QLocale(LANG[lang]))
        tts.setRate(-0.1 if lang == "Arabic" else 0.0)
        self._speaking = False
        tts.say(text)

    def _state(self, state) -> None:
        from PySide6.QtTextToSpeech import QTextToSpeech

        if state == QTextToSpeech.State.Speaking:
            self._speaking = True
        elif state == QTextToSpeech.State.Ready and self._speaking and self._key is not None:
            self._speaking = False
            self._next()
        elif state == QTextToSpeech.State.Error:
            self._finish()

    def stop(self) -> None:
        self._queue = []
        if self._tts is not None and self._key is not None:
            self._key = None          # first: the Ready that stop() brings does not read the next text
            self._tts.stop()
        self._finish()

    def _finish(self) -> None:
        self._key = None
        self._speaking = False
        self.changed.emit(None)


_VOICE: Voice | None = None


def voice() -> Voice:
    global _VOICE
    if _VOICE is None:
        _VOICE = Voice()
    return _VOICE
