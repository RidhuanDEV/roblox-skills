# Animation, VFX, and audio

## Animation and event timing

Identify the rig, reference poses, cue markers, expected priorities, and who owns the animation asset. Check the transition into the action, the accent pose, recovery, and interrupted playback. `AnimationTrack:GetMarkerReachedSignal()` can align a visual or audio cue with a named marker. Bind the listener before playback and clean it up on stop, cancel, rebind, or character replacement. Keep the marker on the presentation side of the authority boundary. [Animation events](https://create.roblox.com/docs/animation/events)

When action and locomotion tracks overlap, inspect the affected joints, track weights, and priority. Higher priorities are evaluated first per joint, and tracks of equal priority blend according to weight. Choose the narrowest change that restores the intended pose, then verify locomotion and interruption. [AnimationPriority](https://create.roblox.com/docs/reference/engine/enums/AnimationPriority)

## Particles and sound

Use `ParticleEmitter:Emit(count)` for a discrete burst and enabled emission with nonzero `Rate` for sustained effects. When an effect stops, decide whether active particles should fade over their lifetime or clear immediately with `Clear()`. For crowded encounters, compare the combined visual effect against the gameplay cue and reduce optional layers before removing a critical telegraph. [ParticleEmitter](https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter)

Use the project's existing audio system. For projects using `Sound` objects, placing a sound under an `Attachment` makes it a point source. An assigned `SoundGroup` can apply a volume multiplier to its sounds, which is useful for categories such as music and effects. Test at near, edge, and far distances. Check repeated cues, clipping, muted-audio play, permissions, and the fallback when an audio asset cannot load. [Sound objects](https://create.roblox.com/docs/sound/objects) · [SoundGroup](https://create.roblox.com/docs/reference/engine/classes/SoundGroup)
