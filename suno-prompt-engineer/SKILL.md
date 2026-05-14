---
name: suno-prompt-engineer
description: Use when the user wants help writing prompts for Suno AI (the text-to-music generator) — crafting style descriptions, structuring lyrics with section tags, choosing genre/mood/instrumentation language, or iterating on a Suno prompt that isn't producing the sound they want. Examples - "write me a Suno prompt for a moody synthwave track", "help me structure lyrics for Suno", "my Suno song sounds too generic, fix the prompt", "what tags does Suno understand", "convert this song idea into a Suno prompt".
---

# Suno Prompt Engineer

A skill for writing effective prompts for Suno (suno.com), a text-to-music AI. Suno takes two inputs in Custom mode: a **Style** field (describes the music) and a **Lyrics** field (the words, with optional structural tags). This skill helps craft both.

## When to use

Invoke when the user:
- Asks for a Suno prompt, Suno lyrics, or Suno style description
- Has a Suno song that "doesn't sound right" and wants the prompt tuned
- Wants to know what tags / keywords / structure Suno responds to
- Is converting a song idea, mood, or reference track into Suno inputs

If the user names a different music-gen tool (Udio, Riffusion, MusicGen), this skill's structural advice still helps but the specific tag syntax may not — say so.

## The Style field (≈200 chars max)

This is where the *sonic* description goes. Be dense and specific. Stack adjectives across these dimensions:

1. **Genre / subgenre** — `synthwave`, `lo-fi hip-hop`, `bossa nova`, `Appalachian folk`, `90s alt-rock`. Specific subgenres beat broad genres.
2. **Mood / energy** — `melancholic`, `triumphant`, `menacing`, `bittersweet`, `frenetic`, `hypnotic`.
3. **Instrumentation** — name 2–4 lead instruments: `analog synth lead`, `fingerpicked nylon guitar`, `808s`, `gated reverb snare`, `Rhodes piano`.
4. **Tempo / feel** — `90 BPM`, `slow-burn`, `4-on-the-floor`, `swung 16ths`, `half-time`.
5. **Production / era** — `vintage tape saturation`, `80s gated drums`, `crisp modern mix`, `bedroom production`, `dusty vinyl`.
6. **Vocal direction** — `breathy female vocal`, `rough male baritone`, `child choir`, `vocoded`, or `instrumental` if no vocals.

**Format**: comma-separated descriptors, most important first. Suno reads earlier tokens with more weight.

Good example:
```
melancholic synthwave, 85 BPM, analog Juno pads, gated snare,
breathy female vocal, neon-noir, tape hiss, 1984 production
```

Anti-patterns to avoid:
- Full sentences ("I want a song that sounds like...") — wastes tokens
- Naming real artists ("like Taylor Swift") — Suno filters these and degrades quality
- Contradictions ("aggressive lullaby", "fast slow song")
- Vague words alone (`good`, `cool`, `nice`) — replace with concrete sonic terms

## The Lyrics field

Use **section tags in square brackets** to control structure. Suno recognizes:

```
[Intro]          [Verse]         [Pre-Chorus]
[Chorus]         [Post-Chorus]   [Bridge]
[Hook]           [Refrain]       [Drop]
[Breakdown]      [Solo]          [Guitar Solo]
[Outro]          [Instrumental]  [End]
```

Production / performance directives also work inside brackets:
```
[Whispered]      [Spoken word]   [Building intensity]
[Half-time]      [Tempo change]  [Key change up]
[Acoustic break] [Drums drop out][Big finish]
[Ad-libs]        [Harmonies]     [Call and response]
```

### Structural patterns that work

A reliable 2-minute structure:
```
[Intro]
[Verse 1]
[Pre-Chorus]
[Chorus]
[Verse 2]
[Pre-Chorus]
[Chorus]
[Bridge]
[Chorus]
[Outro]
```

For shorter clips (≤1 min) drop verse 2 and the bridge.

### Writing the actual words

- **4 lines per section** is the sweet spot. 8 lines often gets truncated.
- **Stress on syllable count, not rhyme scheme.** Suno's melody follows your line lengths — keep them consistent within a section.
- **End rhymes help**, but internal rhyme and assonance are what make Suno sound polished.
- **One image per line.** Concrete nouns beat abstract feelings.
- **The chorus must contain the hook** — the one line you want stuck in the listener's head. Repeat it. Suno will lean into repetition.
- For instrumental tracks, use `[Instrumental]` and leave the lyrics field with only section tags like `[Intro] [Build] [Drop] [Breakdown] [Drop] [Outro]`.

### Non-lyric controls inside the lyrics field

You can scaffold the *arrangement* even on instrumentals:
```
[Intro - sparse piano, 8 bars]
[Build - add strings, rising tension]
[Drop - full band, distorted bass]
[Breakdown - drums only]
[Final drop - everything, key change up a whole step]
[Outro - solo piano fades]
```

## Iteration playbook

When the user's current song "isn't right", diagnose before rewriting:

| Complaint | Likely fix |
|---|---|
| "Too generic" | Style field too broad — add subgenre + era + 2 specific instruments |
| "Wrong tempo / energy" | Add explicit BPM and energy word (`driving`, `laid-back`) |
| "Vocals sound wrong" | Add vocal descriptor (`breathy`, `gritty`, `androgynous`, gender, register) |
| "Structure is messy" | Lyrics need section tags; remove ad-hoc line breaks |
| "Sections blur together" | Add transition tags (`[Build]`, `[Drop]`, `[Drums drop out]`) |
| "Won't stop / cuts off" | Add `[Outro]` and `[End]`, shorten verses |
| "Sounds like elevator music" | Replace adjectives like `smooth`, `nice` with edgier specific ones |
| "Wrong genre flavor" | Front-load the genre tag; remove conflicting descriptors |

## Output format

When delivering a prompt, give the user both fields clearly labeled and ready to paste:

```
STYLE:
melancholic synthwave, 85 BPM, analog Juno pads, gated snare,
breathy female vocal, neon-noir, tape hiss, 1984 production

LYRICS:
[Intro]

[Verse 1]
Neon bleeds across the windshield glass
Every red light asks me how I got here
...

[Chorus]
...
```

If the user asked only for a style or only for lyrics, deliver just that — don't pad.

Offer 2–3 specific dials they can twist next (e.g. "swap `Juno pads` → `DX7 bell pad` for a sharper sound; drop BPM to 75 for more melancholy") so they can iterate without coming back.
