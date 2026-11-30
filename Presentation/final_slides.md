# See2Hear Final Presentation — Background, Architecture, User Flow, and Implementation

Eighteen Pecha Kucha slides, including the title slide, at 20 seconds each (6:00 total for these four sections). Put each **Slide title** into the Google Slides title field and drop in the linked 16:9 SVG as the sole figure — SVGs intentionally omit slide titles, numbers, and footers.

To regenerate every SVG reproducibly from the repository root (zero external Python dependencies):

```sh
python3 Presentation/scripts/build_final_presentation.py
```

For Section 2 (User Interaction), both a **real airport photo mockup** (`svg/user_interaction/photo/`) and a **pure vector illustration** (`svg/user_interaction/vector/`) variant are generated side-by-side so you can choose your preferred visual style.

---

## Title Slide

**Figure:** [title](svg/background/00_title.svg) (full slide; leave the Google Slides title field empty)

---

## Section 0 — Background & Problem Description (3 Slides)

### 0.1 — Airport assistance stops at the gate
**Slide title:** Airport assistance stops at the gate  
**Figure:** [assistance gap](svg/background/01_assistance_gap.svg)  
**20-second script:** Imagine flying with low vision. Family helps you to the entrance, and airport staff help you through check-in. But once you reach the gate area, that assistance stops. Finding your gate, a washroom, or food now means reading airport signs, which is exactly what you cannot easily do yourself.

### 0.2 — Envisioning our system
**Slide title:** Envisioning our system  
**Figure:** [envisioned system](svg/background/02_envisioned_system.svg)  
**20-second script:** This is how we envisioned helping, together with our client, DeafAI, at Waterloo International Airport. A passenger points their phone toward a sign. Vision detects and classifies it, and audio speaks the sign’s information aloud. Everything runs on the phone itself, so no internet connection or extra hardware is needed.

### 0.3 — We chose task-specific modules over one unified model
**Slide title:** We chose task-specific modules over one unified model  
**Figure:** [architecture families](svg/background/03_architecture_families.svg)  
**20-second script:** Our proposal compared two architecture families. A unified model handles vision, language, and reasoning together. Task-specific modules divide that work into smaller pieces, which we can train on airport signs, test separately, and run on a phone. So See2Hear adapts this first approach, starting with how its subsystems interact.

---

## Section 1 — Subsystem Interactions (2 Slides)

### 1.1 — Four on-device subsystems coordinate speech, vision, and haptics
**Slide title:** Four on-device subsystems coordinate speech, vision, and haptics  
**Figure:** [system architecture](svg/interactions/01_system_architecture.svg)  
**20-second script:** Before walking through the app, here is how See2Hear fits together. Four subsystems run completely offline on the iPhone. Orchestration sits in the center. Language turns speech into a structured destination request, Vision inspects live camera frames, and Orchestration coordinates both to drive spoken directions and tactile vibration cues.

### 1.2 — Orchestration decouples fast detection from slow sign verification
**Slide title:** Orchestration decouples fast detection from slow sign verification  
**Figure:** [fast vs slow loop](svg/interactions/02_fast_slow_loop.svg)  
**20-second script:** To stay responsive without reading blurry signs, Orchestration splits every search into two phases. In the fast search loop, Vision scans every frame and triggers gentle vibration once a sign appears. Once the sign stays centered for three frames, a slow verification pass reads details across five frames before speaking.

---

## Section 2 — User Interaction Walkthrough (4 Slides)

> Walkthrough scenario: A passenger asks **"Find a restaurant"** at Waterloo International Airport (`YKF`). Each slide keeps the identical 4-subsystem map on the right, highlighting only the active subsystems.

### 2.1 — Step 1 — Query: One tap captures spoken intent
**Slide title:** Step 1 — Query: One tap captures spoken intent  
**Figure (Photo UI variant):** [user query (photo)](svg/user_interaction/photo/01_user_query.svg)  
**Figure (Pure vector variant):** [user query (vector)](svg/user_interaction/vector/01_user_query.svg)  
**20-second script:** Let’s follow a passenger looking for a restaurant at Waterloo Airport. Watch the subsystem map on the right light up as each step runs. With one tap anywhere on screen, Language listens offline, confirms the request, and hands it to Orchestration. Vision and Haptics stay idle until searching starts.

### 2.2 — Step 2 — Sweep: Sign detection triggers low haptics
**Slide title:** Step 2 — Sweep: Sign detection triggers low haptics  
**Figure (Photo UI variant):** [user sweep (photo)](svg/user_interaction/photo/02_user_sweep.svg)  
**Figure (Pure vector variant):** [user sweep (vector)](svg/user_interaction/vector/02_user_sweep.svg)  
**20-second script:** Next, the passenger slowly sweeps the phone across the terminal. Now Orchestration feeds live frames to Vision’s fast detector. Even though the overhead board stacks washrooms above restaurant, Vision isolates just the restaurant row. Because it is still off-center, Haptics plays a gentle low pulse to keep guiding aim.

### 2.3 — Step 3 — Stop: Centering locks a two-second read
**Slide title:** Step 3 — Stop: Centering locks a two-second read  
**Figure (Photo UI variant):** [user stop (photo)](svg/user_interaction/photo/03_user_stop.svg)  
**Figure (Pure vector variant):** [user stop (vector)](svg/user_interaction/vector/03_user_stop.svg)  
**20-second script:** Guided by that gentle buzz, the passenger centers the sign. Once three frames land inside the target zone, Orchestration switches Haptics to a strong two-second pulse telling the passenger to hold steady. In parallel, Vision’s slow track captures five consecutive frames to read the arrow and estimate distance reliably.

### 2.4 — Step 4 — Feedback: Speech delivers distance and direction
**Slide title:** Step 4 — Feedback: Speech delivers distance and direction  
**Figure (Photo UI variant):** [user feedback (photo)](svg/user_interaction/photo/04_user_feedback.svg)  
**Figure (Pure vector variant):** [user feedback (vector)](svg/user_interaction/vector/04_user_feedback.svg)  
**20-second script:** Once five-frame voting agrees, Haptics turns off immediately and Language speaks the verified answer: “Restaurant sign is five to fifteen meters away. Follow the arrow to the left.” Notice the map on the right—only Orchestration and Language are active, delivering clear eyes-free guidance before waiting for the next request.

---

## Section 3 — Implementation Details: Zoom-In / Zoom-Out (8 Slides)

> Each slide carries a top-right 4-chip zoom breadcrumb (`Vision · Language · Orchestration · Haptic`) lighting up the active subsystem during zoom-in (3.1–3.7) and lighting up all four together on the zoom-out comparison (3.8).

### 3.1 — Nine Core ML models separate detection from reading
**Slide title:** Nine Core ML models separate detection from reading  
**Figure:** [vision two-track](svg/implementation/01_vision_two_track.svg)  
**20-second script:** Now let’s zoom into each subsystem, starting with Vision—highlighted at the top right. Instead of one heavy vision-language model, See2Hear runs nine compact Core ML models offline. Each category—gate, restaurant, and washroom—has a fast YOLO11n detector for sweeping, paired with a MobileNetV3 sign reader and a distance network.

### 3.2 — Targeted crops read details; three cues estimate distance
**Slide title:** Targeted crops read details; three cues estimate distance  
**Figure:** [vision distance and reading](svg/implementation/02_vision_distance_and_reading.svg)  
**20-second script:** On the slow track, targeted crops focus each reader on what matters: the top two-thirds of gate displays for digits one through six, and the destination row for directional arrows. Meanwhile, our custom distance network fuses three inputs—full scene, sign crop, and box geometry—to classify near, medium, or far.

### 3.3 — On-device Qwen2.5 resolves ambiguous queries through dialogue
**Slide title:** On-device Qwen2.5 resolves ambiguous queries through dialogue  
**Figure:** [language understanding](svg/implementation/03_language_understanding.svg)  
**20-second script:** Moving to Language. Apple’s on-device speech recognizer listens with an adaptive pause—short when a request sounds complete, longer when waiting for a gate number. An on-device Qwen2.5 model turns natural speech into strict structured output, asking short follow-up questions when needed—like asking which gate number before starting a search.

### 3.4 — Deterministic speech templates guarantee concise, grounded audio
**Slide title:** Deterministic speech templates guarantee concise, grounded audio  
**Figure:** [language feedback](svg/implementation/04_language_feedback.svg)  
**20-second script:** For spoken output, we intentionally avoid free-form LLM generation. Every search event maps to a short deterministic template—covering search progress, wrong-gate or retry recovery, and final distance plus arrow guidance. Apple’s text-to-speech ducks background audio and cancels immediately if the user taps stop, keeping spoken instructions fast and reliable.

### 3.5 — Centering lock and majority voting filter motion blur
**Slide title:** Centering lock and majority voting filter motion blur  
**Figure:** [orchestration centering and voting](svg/implementation/05_orchestration_centering_voting.svg)  
**20-second script:** Zooming into Orchestration, two simple rules protect against shaky hands and single-frame mistakes. First, a sign must stay inside the middle twenty-four percent of the frame across three overlapping observations to lock on. Second, during the two-second hold, five fresh frames vote independently—requiring at least three matches before speaking.

### 3.6 — Automated error recovery runs behind one accessible button
**Slide title:** Automated error recovery runs behind one accessible button  
**Figure:** [orchestration recovery and ui](svg/implementation/06_orchestration_recovery_ui.svg)  
**20-second script:** Real terminals are messy, so Orchestration builds recovery directly into the loop. Wrong gate screens are remembered and skipped while scanning continues; blurry reads automatically retry up to three times; lost signs immediately resume fast search. Everything sits behind one full-screen, high-contrast Start and Stop button supporting VoiceOver Magic Tap.

### 3.7 — Core Haptics encodes camera alignment in three levels
**Slide title:** Core Haptics encodes camera alignment in three levels  
**Figure:** [haptic design](svg/implementation/07_haptic_design.svg)  
**20-second script:** Finally, Haptics bridges the eyes-free aiming gap without cluttering audio. Using Apple Core Haptics, one continuous looping pulse updates intensity and sharpness dynamically with zero restart lag. Vibration stays off while sweeping empty space, shifts to a gentle low pulse when spotted, and locks to strong high pulses while reading.

### 3.8 — See2Hear adapts task-specific modules for airport sign guidance
**Slide title:** See2Hear adapts task-specific modules for airport sign guidance  
**Figure:** [subsystem comparison](svg/implementation/08_subsystem_comparison.svg)  
**20-second script:** Zooming back out across all four modules, See2Hear adapts Approach One beyond existing task-specific apps like Seeing AI, Lookout, Find My Things, and Sullivan Plus. We replace generic OCR with airport sign-and-distance models, rigid menus with on-device Qwen2.5 dialogue, single snapshots with multi-frame voting, and add continuous haptic aiming.
