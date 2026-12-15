---
applyTo: "**/*worklet*,**/*engine*,**/*.html"
---

# Audio changes

Follow AGENTS.md for module boundaries. Preallocate buffers and compile expressions outside AudioWorkletProcessor.process() and every function it calls. Use the actual sample rate, bounded loops and audio-clock scheduling. Preserve gesture-based context resume, per-context registration, note release and late hook ordering. Keep REC audition and overdub playback outside master capture. Verify TABLE ONLY, BLEND and an isolated silent overdub layer through index.html after changing these paths.
