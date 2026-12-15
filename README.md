# Ghar Saathi

**The smart home that's already in your pocket.**

*Smart Living track · Round 1 idea*

Ghar Saathi turns the phone a family already owns into the sensor and remote for their whole home. It needs no new devices, works offline, and learns each member of the family.

---

## The problem

Indian homes are full of things nobody can see:

- **Gas runs out mid-cooking.** There is no way to see how much LPG is left in the cylinder, and a refill takes time to arrive.
- **The electricity bill jumps a slab.** In Delhi, up to 200 units a month is free. Cross that line and the subsidy drops to 50%, capped at ₹800. Families find out only when the bill arrives.
- **Beeps and error codes nobody understands.** Inverters beep in patterns. Washing machines flash "E4". Families guess, or pay for a technician visit.

Smart-home kits need extra hardware. Voice assistants can't sense any of this.

## Who has it

Multi-generation households with ordinary, non-smart appliances. A typical home:

| Who | Their situation |
|---|---|
| **Dadi** (grandmother) | Speaks only Hindi, cooks the morning meals, finds small text hard to read |
| **Mom** | Books the gas refill and keeps the monthly budget |
| **Dad** | Sets the AC to 22°C every night, then is shocked by the bill |
| **Kid** | Leaves the TV and AC running after he walks out |

Four people with four different needs, in a home with no smart devices.

## What the app does (Phase 1)

### 1. Gas level check
Tap the cylinder with a steel spoon while holding the phone near it. The phone listens to the ring, estimates how much gas is left and tells you the right day to book a refill.

**Phone uses:** microphone, accelerometer, on-device AI

### 2. Electricity bill forecast
Take a photo of the electricity meter once a day. The app reads the number, learns your daily use, forecasts the month's units and warns you days before you cross a slab, with a simple fix such as "set the AC to 25°C".

**Phone uses:** camera, on-device text recognition

### 3. Beep and error-code help
Let the phone hear an appliance beep, or point the camera at a code like "E4". The app explains what is wrong and whether it is safe to fix yourself or time to call a technician. It also switches old ACs and TVs on and off through the phone's IR blaster.

**Phone uses:** microphone, camera, IR blaster

## Personal for every family member

One assistant, four different behaviours:

| Who | What it knows | What it does |
|---|---|---|
| **Dadi** | Speaks only Hindi, cooks the morning meals | Warns her by voice at 6:30 AM: "Aaj gas kam hai" ("Gas is low today") |
| **Mom** | Handles refills and the budget | Sends the run-out date with a one-tap booking reminder |
| **Dad** | Sets the AC to 22°C every night | Shows what 25°C would save in rupees, and changes it only if he agrees |
| **Kid** | Leaves the TV and AC on | Gives a playful nudge, then switches them off through the IR blaster |

How it learns, without forms to fill in:

- **Voices:** on-device voice recognition tells family members apart, so "turn up the AC" means Dad's setting, not the kid's.
- **Daily routines:** charging overnight shows when people sleep, leaving home Wi-Fi shows when they go out, and the calendar shows guests and festivals.
- **Corrections:** "No, we cook more on Sundays" is remembered.
- **Privacy:** every memory stays on the phone. Nothing is uploaded.

## System architecture

Everything runs inside the phone. The app has four layers: it **senses** the home, **understands** what it sensed with on-device AI, **decides** what matters using a private memory of the family, and **acts** by alerting the right person or controlling an appliance.

```mermaid
flowchart TB
    subgraph PHONE["Inside the phone: nothing leaves it"]
        direction TB
        subgraph SENSE["1. Sensing layer"]
            MIC["Microphone"]
            ACC["Accelerometer"]
            CAM["Camera"]
            VIN["Voice input"]
            CTX["Context signals: charging, home Wi-Fi, calendar"]
        end
        subgraph UNDERSTAND["2. On-device AI layer"]
            TAP["Tap analyser: gas level from the ring"]
            SND["Sound classifier: appliance beeps"]
            OCR["Text recognition: meter readings and error codes"]
            SPK["Speaker recognition: who is talking"]
            STT["Speech to text: Hindi and English"]
        end
        subgraph DECIDE["3. Home brain"]
            MEM[("Home memory: family profiles, appliances, usage history")]
            PRED["Prediction engine: gas run-out day, monthly units vs slab"]
            LIB["Error-code library: meaning and safe-or-call advice"]
            NUDGE["Nudge engine: who to tell, when and how"]
        end
        subgraph ACT["4. Action layer"]
            NOTE["Personal notifications"]
            TTS["Voice replies in Hindi or English"]
            IR["IR blaster: AC and TV control"]
        end
    end

    MIC --> TAP
    ACC --> TAP
    MIC --> SND
    CAM --> OCR
    VIN --> SPK
    VIN --> STT
    CTX --> MEM

    TAP --> MEM
    SND --> LIB
    OCR --> MEM
    OCR --> LIB
    SPK --> NUDGE
    STT --> NUDGE

    MEM --> PRED
    PRED --> NUDGE
    LIB --> NUDGE
    MEM --> NUDGE

    NUDGE --> NOTE
    NUDGE --> TTS
    NUDGE --> IR
```

### What each layer does

| Layer | Parts | Job |
|---|---|---|
| **1. Sensing** | Microphone, accelerometer, camera, voice input, context signals | Collect raw signals from the home using only the phone's own hardware |
| **2. On-device AI** | Tap analyser, sound classifier, text recognition, speaker recognition, speech to text | Turn raw signals into facts: "gas is at half", "meter reads 4,512", "this is Dad speaking" |
| **3. Home brain** | Home memory, prediction engine, error-code library, nudge engine | Remember each family member and the home's history, predict what happens next, and decide who needs to know |
| **4. Action** | Notifications, voice replies, IR blaster | Tell the right person in the right language, or act on an appliance directly |

### Example: one gas level check, end to end

The numbers here are an example of what the app would say.

```mermaid
sequenceDiagram
    actor Dadi
    participant S as Microphone and accelerometer
    participant T as Tap analyser
    participant M as Home memory
    participant P as Prediction engine
    participant N as Nudge engine
    actor Mom
    Dadi->>S: Taps the cylinder with a spoon
    S->>T: Sound and vibration of the tap
    T->>M: Gas level is Half
    M->>P: Past levels and this family's usage
    P->>N: Gas runs out in about 6 days
    N->>Dadi: Voice note in Hindi: gas is half full
    N->>Mom: Book a refill by Friday, with a one-tap reminder
```

### Design choices

- **Phone only.** No extra hardware, so it works in any home that already has the phone.
- **On-device and offline.** The app keeps a detailed memory of the family, so that memory never leaves the phone. It also keeps working without internet.
- **One shared memory.** All three features write to the same home memory, so a new feature (like water-tank alerts) plugs into the same brain instead of becoming a separate app.
- **Person first, not device first.** The nudge engine decides who should hear about each event, so the same event reaches Dadi as a Hindi voice note and Mom as a booking reminder.

### Planned tech stack

| Part | Built with |
|---|---|
| App | Android (Kotlin) |
| Text recognition | Google ML Kit, on-device |
| Tap analyser and sound classifier | TensorFlow Lite models |
| Speaker recognition | On-device speaker-embedding model (TensorFlow Lite) |
| Speech in and out | Android speech recognition and text-to-speech, Hindi and English |
| Home memory | Room (SQLite) database on the phone |
| IR control | Android `ConsumerIrManager` |
| Reminders | Android WorkManager and notifications |

## Why it's new

| What exists today | What it does | What it can't do |
|---|---|---|
| Smart-LPG kits | Measure gas with a load cell and sensors fitted to the cylinder | Work without extra hardware in every home |
| Alexa+ | Recognises family members' voices and speaks Hindi and Hinglish | Hear the gas level, read your meter or explain an error code |
| Android Sound Notifications | Alerts you when an appliance beeps | Tell you what the beep means |

Each of these does one piece. **Ghar Saathi senses, explains and acts, using only the phone, fully offline.**

## Feasibility

Built from standard Android building blocks:

- **On-device text recognition** (Google ML Kit) reads the meter and error codes.
- **Android's infrared API** (`ConsumerIrManager`) drives the IR blaster on phones like the iQOO 13 and iQOO 15.
- **An on-device sound model** (TensorFlow Lite) recognises beep patterns and the cylinder's ring.
- **On-device voice recognition** tells family members apart.
- **A local database** holds the family memory, so nothing leaves the phone.

**The riskiest part is the gas level check, so we test it first.** Research has already used a gas cylinder's resonant frequency to measure its liquid level. We start with three levels (Full, Half, Book now) and train on taps recorded from cylinders weighed on a bathroom scale.

The recording method and analysis script are in [`experiments/gas-tap-test`](experiments/gas-tap-test).

## Roadmap

- **Phase 1 (this hackathon):** gas level check, electricity bill forecast, beep and error-code help, IR control of ACs and TVs
- **Phase 2:** water-tank overflow alerts, mosquito detection at night, warranty and service reminders

## Real-world impact

- **No surprises:** know days ahead before the gas runs out.
- **Lower bills:** a warning comes before the bill crosses a slab.
- **Elders included:** Hindi voice, so no reading is needed.
- **Zero hardware:** works in any home that already has the phone.

## Team

- Apurv (Team Lead)
- Arnav
- Kartikey

## References

1. Delhi electricity subsidy (200 units free, 50% subsidy capped at ₹800 for 201–400 units): [ThePrint, Aug 2026](https://theprint.in/india/delhi-govt-considers-giving-power-consumers-option-to-opt-out-of-subsidy/3021878/)
2. LPG run-out problem in Indian homes: [Smart LPG Cylinder Monitoring and Explosion Management System, IEEE](https://ieeexplore.ieee.org/document/9425101)
3. Existing smart-LPG systems use a load cell and gas sensors: [IoT-based LPG cylinder monitoring, MDPI Engineering Proceedings](https://mdpi.com/2673-4591/82/1/9)
4. Measuring LPG level from the cylinder's resonant frequencies: [University of Aveiro thesis](https://ria.ua.pt/bitstream/10773/28401/1/TeseFinal.pdf)
5. Alexa+ in India recognises family members and supports Hindi and Hinglish: [About Amazon India](https://www.aboutamazon.in/news/devices-and-alexa/alexa-plus-launch-india)
6. Android Sound Notifications detects appliance beeping: [Google Accessibility Help](https://support.google.com/accessibility/android/answer/10092548)
7. iQOO 13 has an IR blaster: [iQOO Community](https://community.iqoo.com/in/thread/73474)
