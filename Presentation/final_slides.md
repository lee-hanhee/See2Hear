# See2Hear Final Presentation — Full 32-Slide Deck & Scripts

Thirty-two Pecha Kucha slides — including the Title Slide, 2 Section Dividers (table-of-contents transitions & breathers), and 29 content/closing slides — at 20 seconds each (10:40 total, or 10:00 if pausing briefly on dividers). Every content SVG and high-resolution **`3200×1800` PNG** already embeds its single-line claim title directly in the header, so you can drop each PNG straight onto a **blank** Google Slides layout — slide numbers and footers remain omitted so slides can be reordered freely, and figure bodies stay strictly **≤ 20 words** (excluding the slide title).

To regenerate every SVG, standalone icon, and `3200×1800` (2×) PNG reproducibly from the repository root (zero external Python dependencies):

```sh
python3 Presentation/scripts/build_final_presentation.py --png
```

For Section 2 (User Interaction), both a **real airport photo mockup** (`png/user_interaction/photo/`) and a **pure vector illustration** (`png/user_interaction/vector/`) variant are generated side-by-side so you can choose your preferred visual style.

---

## Title Slide

**Slide title:** (none — full-bleed cover slide; leave the Google Slides title field empty)  
**Figure:** [title (svg)](svg/background/00_title.svg) · [png](png/background/00_title.png)  
**20-second script:** Welcome everyone. We are Ashmita, Gabriel, Gordon, and Hanhee, presenting See2Hear—our capstone project with DeafAI Inc. See2Hear helps low-vision passengers independently locate washrooms, restaurants, and boarding gates at Waterloo International Airport. Running completely on an iPhone, it turns overhead airport signs into tactile and spoken guidance: point, feel, hear.

---

## Section 0 — Background & Problem Description (3 Slides)

### 0.1 — Airport assistance stops at the gate
**Slide title:** Airport assistance stops at the gate  
**Figure:** [assistance gap (svg)](svg/background/01_assistance_gap.svg) · [png](png/background/01_assistance_gap.png)  
**20-second script:** Imagine flying with low vision. Family helps you to the entrance, and airport staff help you through check-in. But once you reach the gate area, that assistance stops. Finding your gate, a washroom, or food now means reading airport signs, which is exactly what you cannot easily do yourself.

### 0.2 — Envisioning our system
**Slide title:** Envisioning our system  
**Figure:** [envisioned system (svg)](svg/background/02_envisioned_system.svg) · [png](png/background/02_envisioned_system.png)  
**20-second script:** This is how we envisioned helping, together with our client, DeafAI, at Waterloo International Airport. A passenger points their phone toward a sign. Vision detects and classifies it, and audio speaks the sign’s information aloud. Everything runs on the phone itself, so no internet connection or extra hardware is needed.

### 0.3 — We chose task-specific modules over one unified model
**Slide title:** We chose task-specific modules over one unified model  
**Figure:** [architecture families (svg)](svg/background/03_architecture_families.svg) · [png](png/background/03_architecture_families.png)  
**20-second script:** Our proposal compared two architecture families. A unified model handles vision, language, and reasoning together. Task-specific modules divide that work into smaller pieces, which we can train on airport signs, test separately, and run on a phone. So See2Hear adapts this first approach, starting with how its subsystems interact.

---

## Section Divider 1 — Design and Subsystems

**Slide title:** (none — full-bleed section opener; leave the Google Slides title field empty)  
**Figure:** [divider design (svg)](svg/dividers/divider_design.svg) · [png](png/dividers/divider_design.png)  
**20-second script:** Let’s pause and preview Design and Subsystems. Here is what comes next. First, we show how our four on-device modules interact. Next, we walk step by step through a passenger’s search experience. Then we zoom into Vision, Language, Haptics, and Orchestration, before closing this part with our airport dataset.

---

## Section 1 — Subsystem Interactions (2 Slides)

### 1.1 — Four on-device subsystems coordinate speech, vision, and haptics
**Slide title:** Four on-device subsystems coordinate speech, vision, and haptics  
**Figure:** [system architecture (svg)](svg/interactions/01_system_architecture.svg) · [png](png/interactions/01_system_architecture.png)  
**20-second script:** Before walking through the app, here is how See2Hear fits together. Four subsystems run completely offline on the iPhone. Orchestration sits in the center. Language turns speech into a structured destination request, Vision inspects live camera frames, and Orchestration coordinates both to drive spoken directions and tactile vibration cues.

### 1.2 — Orchestration decouples fast detection from slow sign verification
**Slide title:** Orchestration decouples fast detection from slow sign verification  
**Figure:** [fast vs slow loop (svg)](svg/interactions/02_fast_slow_loop.svg) · [png](png/interactions/02_fast_slow_loop.png)  
**20-second script:** To stay responsive without reading blurry signs, Orchestration splits every search into two phases. In the fast loop, Vision scans every frame and scales guiding haptics as the sign nears center. After two consecutive sightings, a slow pass verifies both frames in parallel with a two-second high pulse before speaking.

---

## Section 2 — User Interaction Walkthrough (4 Slides)

> Walkthrough scenario: A passenger asks **"Find a restaurant"** at Waterloo International Airport (`YKF`). Each slide keeps the identical 4-subsystem map on the right, highlighting only the active subsystems.

### 2.1 — Step 1 — Query: One tap captures spoken intent
**Slide title:** Step 1 — Query: One tap captures spoken intent  
**Figure (Photo UI variant):** [user query photo (svg)](svg/user_interaction/photo/01_user_query.svg) · [png](png/user_interaction/photo/01_user_query.png)  
**Figure (Pure vector variant):** [user query vector (svg)](svg/user_interaction/vector/01_user_query.svg) · [png](png/user_interaction/vector/01_user_query.png)  
**20-second script:** Let’s follow a passenger looking for a restaurant at Waterloo Airport. Watch the subsystem map on the right light up as each step runs. With one tap anywhere on screen, Language listens offline, confirms the request, and hands it to Orchestration. Vision and Haptics stay idle until searching starts.

### 2.2 — Step 2 — Sweep: Sign detection scales guiding haptics
**Slide title:** Step 2 — Sweep: Sign detection scales guiding haptics  
**Figure (Photo UI variant):** [user sweep photo (svg)](svg/user_interaction/photo/02_user_sweep.svg) · [png](png/user_interaction/photo/02_user_sweep.png)  
**Figure (Pure vector variant):** [user sweep vector (svg)](svg/user_interaction/vector/02_user_sweep.svg) · [png](png/user_interaction/vector/02_user_sweep.png)  
**20-second script:** Next, the passenger slowly sweeps the phone across the terminal. Now Orchestration feeds live frames to Vision’s fast detector. Even though the overhead board stacks washrooms above restaurant, Vision isolates just the restaurant row. As the sign moves closer to center, Haptics smoothly ramps its guiding pulse to steer aim.

### 2.3 — Step 3 — Stop: Two sightings lock a read
**Slide title:** Step 3 — Stop: Two sightings lock a read  
**Figure (Photo UI variant):** [user stop photo (svg)](svg/user_interaction/photo/03_user_stop.svg) · [png](png/user_interaction/photo/03_user_stop.png)  
**Figure (Pure vector variant):** [user stop vector (svg)](svg/user_interaction/vector/03_user_stop.svg) · [png](png/user_interaction/vector/03_user_stop.png)  
**20-second script:** Guided by that strengthening pulse, the passenger centers the sign. After two consecutive centered sightings, Orchestration pauses capture and triggers a strong two-second high pulse telling the passenger to hold steady. In parallel, Vision’s slow track reads both captured frames, requiring full two-of-two agreement on the arrow and distance band.

### 2.4 — Step 4 — Feedback: Speech delivers distance and direction
**Slide title:** Step 4 — Feedback: Speech delivers distance and direction  
**Figure (Photo UI variant):** [user feedback photo (svg)](svg/user_interaction/photo/04_user_feedback.svg) · [png](png/user_interaction/photo/04_user_feedback.png)  
**Figure (Pure vector variant):** [user feedback vector (svg)](svg/user_interaction/vector/04_user_feedback.svg) · [png](png/user_interaction/vector/04_user_feedback.png)  
**20-second script:** Once both sighting frames agree, Haptics turns off immediately and Language speaks the verified answer: “Restaurant sign is five to fifteen meters away. Follow the arrow to the left.” Notice the map on the right—only Orchestration and Language are active, delivering clear eyes-free guidance before waiting for the next request.

---

## Section 3 — Implementation Details: Zoom-In / Zoom-Out (9 Slides)

> Each slide carries a top-right 4-icon zoom breadcrumb (`Vision · Language · Haptic · Orchestration`) lighting up the active subsystem during zoom-in (3.1–3.8) and lighting up all four together on the zoom-out comparison (3.9).

### 3.1 — Vision Subsystem
**Slide title:** Vision Subsystem  
**Figure:** [vision two-track (svg)](svg/implementation/01_vision_two_track.svg) · [png](png/implementation/01_vision_two_track.png)  
**Simplified version:** [SVG](svg/implementation/00_vision_two_track.svg) · [PNG](png/implementation/00_vision_two_track.png)  
**20-second script:** Now let’s zoom into each subsystem, starting with Vision—highlighted at the top right. Instead of one heavy vision-language model, See2Hear runs nine compact Core ML models offline. Each category—gate, restaurant, and washroom—has a fast YOLO11n detector for sweeping, paired with a MobileNetV3 sign reader and a distance network.

### 3.2 — Targeted crops read details; three cues estimate distance
**Slide title:** Targeted crops read details; three cues estimate distance  
**Figure:** [vision distance and reading (svg)](svg/implementation/02_vision_distance_and_reading.svg) · [png](png/implementation/02_vision_distance_and_reading.png)  
**20-second script:** On the slow track, targeted crops focus each reader on what matters: the top two-thirds of gate displays for digits one through six, and the destination row for directional arrows. Meanwhile, our custom distance network fuses three inputs—full scene, sign crop, and box geometry—to classify near, medium, or far.

### 3.3 — Fast parser and Qwen2.5-1.5B resolve queries offline
**Slide title:** Fast parser and Qwen2.5-1.5B resolve queries offline  
**Figure:** [language understanding (svg)](svg/implementation/03_language_understanding.svg) · [png](png/implementation/03_language_understanding.png)  
**20-second script:** Moving to Language. Apple’s on-device speech recognizer listens with an adaptive pause—short when a request sounds complete, longer when waiting for a gate number. A fast rule-based parser handles clear requests immediately, while ambiguous phrasing falls back to on-device Qwen2.5-1.5B, which asks short follow-up questions before starting a search.

### 3.4 — Deterministic speech templates guarantee concise, grounded audio
**Slide title:** Deterministic speech templates guarantee concise, grounded audio  
**Figure:** [language feedback (svg)](svg/implementation/04_language_feedback.svg) · [png](png/implementation/04_language_feedback.png)  
**20-second script:** For spoken output, we intentionally avoid free-form LLM generation. Every search event maps to a short deterministic template—covering search progress, wrong-gate or retry recovery, and final distance plus arrow guidance. Apple’s text-to-speech ducks background audio and cancels immediately if the user taps stop, keeping spoken instructions fast and reliable.

### 3.5 — Core Haptics ramps intensity smoothly toward frame center
**Slide title:** Core Haptics ramps intensity smoothly toward frame center  
**Figure:** [haptic design (svg)](svg/implementation/05_haptic_design.svg) · [png](png/implementation/05_haptic_design.png)  
**20-second script:** Next, Haptics bridges the eyes-free aiming gap without cluttering audio. Using Apple Core Haptics, one continuous four-hundred-millisecond looping pulse updates intensity and sharpness with zero restart lag. Vibration stays off over empty space, ramps smoothly from ten to seventy-five percent as a sign centers, and locks at one hundred percent.

### 3.6 — Orchestration Subsystem
**Slide title:** Orchestration Subsystem  
**Figure:** [orchestration states (svg)](svg/implementation/09_orchestration.svg) · [png](png/implementation/09_orchestration.png)  
**20-second script:** Finally, Orchestration coordinates five main states. Starting activates Listening through Language. A query triggers a spoken announcement, then Searching with Vision and guiding haptics. Two sightings trigger Reading and a strong pulse. Speaking delivers the result, then either resumes searching for another attempt or returns to Listening for the next request.

### 3.7 — Two sightings and full agreement filter motion blur
**Slide title:** Two sightings and full agreement filter motion blur  
**Figure:** [orchestration centering and voting (svg)](svg/implementation/06_orchestration_centering_voting.svg) · [png](png/implementation/06_orchestration_centering_voting.png)  
**20-second script:** Inside Orchestration, two lightweight rules filter shaky hands without wasting latency. First, a sign must stay inside the middle twenty-four percent of the frame across two consecutive sightings to pause capture. Second, during the two-second high haptic pulse, Vision reads both captured frames—requiring full two-of-two agreement before speaking.

### 3.8 — Automated error recovery runs behind one accessible button
**Slide title:** Automated error recovery runs behind one accessible button  
**Figure:** [orchestration recovery and ui (svg)](svg/implementation/07_orchestration_recovery_ui.svg) · [png](png/implementation/07_orchestration_recovery_ui.png)  
**20-second script:** Real terminals are messy, so Orchestration builds recovery directly into the loop. Wrong gate screens are remembered and skipped while scanning continues; blurry reads automatically retry up to three times; lost signs immediately resume fast search. Everything sits behind one full-screen, high-contrast Start and Stop button supporting VoiceOver Magic Tap.

### 3.9 — See2Hear adapts task-specific modules for airport sign guidance
**Slide title:** See2Hear adapts task-specific modules for airport sign guidance  
**Figure:** [subsystem comparison (svg)](svg/implementation/08_subsystem_comparison.svg) · [png](png/implementation/08_subsystem_comparison.png)  
**20-second script:** Zooming back out across all four modules, See2Hear adapts Approach One beyond existing task-specific apps like Seeing AI, Lookout, Find My Things, and Sullivan Plus. We replace generic OCR with nine airport sign-and-distance models, rigid menus with fast parsing plus Qwen2.5-1.5B, basic buzzes with closeness-ramped haptics, and two-frame agreement.

---

## Section 4 — Video Sign Dataset (3 Slides)

### 4.1 — Dataset: Airport Footage
**Slide title:** Dataset: Airport Footage  
**Figure:** [video collection (svg)](svg/dataset/01_video_collection.svg) · [png](png/dataset/01_video_collection.png)  
**20-second script:** Public sign datasets like BVI and SiGNgapore2D contain fewer than ten washroom or restaurant signs and zero airport gate displays. To build a reliable vision pipeline, we recorded twelve one-minute walkthroughs at Waterloo International Airport, splitting strictly by video—eleven for training and one held-out test video—to prevent frame leakage.

### 4.2 — Dataset: Airport Footage
**Slide title:** Dataset: Airport Footage  
**Figure:** [video samples and labels (svg)](svg/dataset/02_video_samples_and_labels.svg) · [png](png/dataset/02_video_samples_and_labels.png)  
**20-second script:** Real airport footage includes clear boards, cropped edges, distant signs, and motion blur. Our annotations capture bounding boxes, directional arrows or gate digits one through six, and three distance bands: near, medium, and far. These bands are visual estimates of distance, rather than measurements from a depth sensor.

### 4.3 — Airport layout creates severe class and distance skew
**Slide title:** Airport layout creates severe class and distance skew  
**Figure:** [video distribution (svg)](svg/dataset/03_video_distribution.svg) · [png](png/dataset/03_video_distribution.png)  
**20-second script:** Looking at dataset balance, training positives span four hundred seventeen washroom, two hundred seventy-eight restaurant, and three hundred forty-four gate signs. On our held-out test video, terminal geometry creates sharp distance skew: zero near gates and zero far restaurants—a real-world constraint our evaluation will examine closely.

---

## Section Divider 2 — Evaluation & Discussion

**Slide title:** (none — full-bleed section opener; leave the Google Slides title field empty)  
**Figure:** [divider evaluation (svg)](svg/dividers/divider_evaluation.svg) · [png](png/dividers/divider_evaluation.png)  
**20-second script:** Now let’s pause and preview Evaluation and Discussion. First, we benchmark sign detection, reading, and distance accuracy on our held-out airport video. Next, we show See2Hear running live on an iPhone and compare it against existing assistive apps. Finally, we discuss our design trade-offs, next steps, and closing takeaways.

---

## Section 5 — Evaluation & Discussion (8 Slides)

### 5.1 — Evaluation: Vision — Sign detection
**Slide title:** Evaluation: Vision  
**Figure:** [SVG](svg/implementation/10_visual_eval.svg) · [PNG](png/implementation/10_visual_eval.png)  
**20-second script:** We evaluated sign detection on one hundred held-out airport frames. Each matrix compares actual sign presence with predicted presence. Percentages use all evaluated queries for that category, excluding omitted annotations. Gate and restaurant detection are strongest; washrooms produce more misses. These presence scores are separate from bounding-box localization accuracy.

### 5.2 — Evaluation: Vision — Reading and distance
**Slide title:** Evaluation: Vision  
**Figure:** [SVG](svg/implementation/11_visual_eval.svg) · [PNG](png/implementation/11_visual_eval.png)  
**20-second script:** Next, we isolate reading and distance using annotated boxes. Gate reading covers digits five and six. Arrow reading pools restaurant and washroom examples, while distance estimation pools all three sign categories. We sum counts before calculating percentages, giving each example equal weight. Dashes indicate classes without actual examples.

### 5.3 — See2Hear running live
**Slide title:** See2Hear running live  
**Figure:** [live demo (svg)](svg/evaluation/01_live_demo.svg) · [png](png/evaluation/01_live_demo.png) + [phone GIF](gif/evaluation/01_live_demo.gif) — title is embedded in this figure (leave the Google Slides title field empty); the SVG leaves the left panel empty — in Google Slides (10″ × 5.625″) place the GIF at x 1.25″, y 0.82″, size 2.57″ × 4.42″.  
**20-second script:** Here is See2Hear running live in the airport, recorded straight from the phone's screen. As the passenger walks, the detector boxes washroom and restaurant signs more than twenty times per second. Everything runs on the phone itself, with no internet. So how does that compare with the apps people use today?

### 5.4 — Comparing See2Hear with others
**Slide title:** Comparing See2Hear with others  
**Figure:** [app comparison (svg)](svg/evaluation/02_pugh_chart.svg) · [png](png/evaluation/02_pugh_chart.png) — title is embedded in this figure (leave the Google Slides title field empty). Feature checklist: a check means the app has the feature; sources are documented in `scripts/build_evaluation.py`. Approved exception to the 20-word cap (29 words).  
**20-second script:** Against four popular assistive apps, only See2Hear checks every box. Seeing AI and Lookout work only partly offline and lack sign search and haptic guidance. Be My Eyes and Aira read any sign through human helpers, but need internet and a person on call. See2Hear does it all on-device.

### 5.5 — Design trade-offs: specialized and small, by choice
**Slide title:** Design trade-offs: specialized and small, by choice  
**Figure:** [discussion (svg)](svg/evaluation/03_discussion.svg) · [png](png/evaluation/03_discussion.png)  
**20-second script:** Building on that comparison, each advantage came from a deliberate design trade-off. We specialized in airport signs rather than any environment. We chose small on-device models, nine compact vision networks and a 1.5-billion-parameter language model, accepting some accuracy for real-time speed. And fixed speech templates trade flexibility for concise, grounded answers.

### 5.6 — Next steps: faster, broader, and tested with users
**Slide title:** Next steps: faster, broader, and tested with users  
**Figure:** [future directions (svg)](svg/evaluation/04_future_directions.svg) · [png](png/evaluation/04_future_directions.png)  
**20-second script:** Looking ahead, we see five directions. We have only measured speed on an iPhone 17 Pro, so we will benchmark newer and older devices. We would add exit, baggage, and security signs, port to Android, smart glasses, and Apple Watch, test camera and haptics integration, and run studies with blind travellers.

### 5.7 — See2Hear picks up where assistance stops
**Slide title:** See2Hear picks up where assistance stops  
**Figure:** [summary (svg)](svg/evaluation/05_summary.svg) · [png](png/evaluation/05_summary.png)  
**20-second script:** To conclude: airport assistance stops at the gate, and See2Hear picks up right there. It runs in real time at over twenty frames per second, entirely on-device across vision and language, with no internet connection. The passenger simply points the phone, feels the guidance, and hears the answer.

### 5.8 — Closing: See2Hear · Point. Feel. Hear.
**Slide title:** (none — full-bleed closing slide; leave the Google Slides title field empty)  
**Figure:** [closing (svg)](svg/evaluation/05_conclusion.svg) · [png](png/evaluation/05_conclusion.png)  
**20-second script:** So that is See2Hear: a phone that guides low-vision passengers to airport signs with haptics, then reads those signs out loud. Thank you to our client, DeafAI, and to everyone who supported this project along the way. Point. Feel. Hear. We would be happy to take any of your questions.
