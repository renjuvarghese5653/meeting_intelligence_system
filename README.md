# Meeting Intelligence System

A local-first Meeting Intelligence system that converts meeting audio into structured, speaker-aware insights.

The current prototype uses:

- **Parakeet.cpp** — speech-to-text transcription
- **pyannote.audio** — speaker diarization
- **Qwen** — local LLM-based meeting analysis
- **Python** — pipeline orchestration

The goal is to evolve this prototype into a reliable Meeting Intelligence platform capable of producing transcripts, speaker attribution, summaries, decisions, action items, questions, follow-ups, risks, and other meeting insights.

## Current Architecture

```text
                    Meeting Audio
                         │
                         ▼
                ┌─────────────────┐
                │   Parakeet.cpp  │
                │  Speech-to-Text │
                └────────┬────────┘
                         │
                         ▼
                 Timestamped Words
                         │
                         │
          ┌──────────────┴──────────────┐
          │                             │
          ▼                             ▼
 ┌─────────────────┐           ┌─────────────────┐
 │    pyannote     │           │   Transcription │
 │     Speaker     │           │      Output     │
 │   Diarization   │           │                 │
 └────────┬────────┘           └────────┬────────┘
          │                             │
          └──────────────┬──────────────┘
                         ▼
                 Speaker-Aware
                    Transcript
                         │
                         ▼
                ┌─────────────────┐
                │   Local Qwen    │
                │       LLM       │
                └────────┬────────┘
                         │
                         ▼
              Structured Meeting Analysis
                         │
          ┌──────────────┼──────────────┐
          ▼              ▼              ▼
       Summary       Key Points     Q&A
          │              │              │
          ▼              ▼              ▼
     Decisions     Action Items    Follow-ups
                         │
                         ▼
                       Risks
