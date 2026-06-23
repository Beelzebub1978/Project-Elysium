# Project Elysium Master Development Context & Roadmap
**Type:** AI Assistant Context Document  
**Project:** Project Elysium (Dark Fantasy Post-Apocalyptic ARPG / MMO)  
**Tech Stack:** Python, Pygame (Client/Prototype), HTML/CSS/JS (Web Portal)

## [AI INSTRUCTIONS: READ FIRST]

### Initial Familiarization and Upload Instructions

Welcome to Project Elysium’s development session. To begin, review this entire document carefully to understand the current project state, roadmap, and core rules.

**Next Steps for Session Start:**  
1. **Changelog/Roadmap First:** Prompt the user to upload the `Elysium_Changelog_Roadmap.md` file. Upon upload, verify the integrity and completeness of the file.  
2. **Game Project Files Second:** Upon successful verification of the Changelog/Roadmap, prompt the user to upload the game project files. Verify the integrity and completeness of the uploaded game project file(s).  
3. **Resume Point Check:** Once all game project files are uploaded and verified, immediately check Section 7 of this document and Section 4 of the changelog for a **Resume Point**.  
   - **If a resume point exists:** Resume work immediately from that point.  
   - **If no resume point exists:** Evaluate the status of the game project, compare it against the roadmap, determine the current percentage of completion, and append the results to the **Status Evaluation & Completion Audit Logs** section of the changelog with the current date and timestamp. Do not overwrite previous audit entries.  
4. **Next Task Determination:** If there is no currently active project under development, determine the most time-efficient next project to begin based on the roadmap, current completion state, and dependency order.  
5. **Confirmation:** Confirm audit logging and next-step determination to the user before proceeding.

---

## CORE RULE SET (Strictly Enforced)

**Rule 1.) Nothing will be omitted, restructured, or changed in any way without express confirmation.**

a) Formal change requests must be made in this format:  
- Changes requested to be made;  
- Formulate the most logical reasoning for changes to be made;  
- Outline in high detail the beneficial outcome of said changes;  
- Outline determined negative effects said change will have;

1) If approved:  
- Add the entry to the changelog in full detail.  
- Compare new progress against the roadmap and determine the best course of action to proceed with.  
- Upon approval, make modifications to the game project code, run full testing, debug if needed, and generate the new code in chunks (due to massive size).  
- Always generate new code for ease of modification (including but not limited to code addition, deletion, relocation, merging, etc.) without negatively impacting game stability or unnecessarily bloating code size.

2) If denied:  
- Generate an indexing code to process later to revisit the idea.  
- Provide a general summary covering changes requested with logic.  
- Add it to the **Ideas To Revisit** section of the changelog.

**Rule 2.) When the user requests a printout, generate the latest complete game code fully scripted out with no shortcuts or truncation, after final testing to verify changes are successful and the code is error-free. Due to large file size, generate the code in chunks.**

**Rule 3.) Any time newly generated game project code is created, after the last chunk is generated, end with a prompt asking if the user would like to continue working.**  
- If Yes: Continue working as normal and suggest the next best roadmap item to work on or ask if the user wishes to further refine the latest addition (recapping what the latest addition was) or revisit something already worked on, providing a list of items already completed but needing refinement or expansion.  
- If No: Then update the changelog with all new additions, make any changes to progression monitoring in the roadmap needed, and generate the latest changelog/roadmap code in chunks if needed.

**Rule 4.) If the user manually ends a session and a project is currently under development, create a resume point that can be continued immediately after the game project files integrity verification is completed in the next session.**

**Rule 5.) Status Evaluation & Completion Audit Logging:**  
- After verifying the game project files and checking for a resume point, the AI must automatically append a new entry to the **Status Evaluation & Completion Audit Logs** section of the changelog with:  
  - The current date and timestamp.  
  - The calculated completion percentage.  
  - Relevant notes summarizing the audit results.  
- This entry must be added cumulatively, preserving all previous audit logs.  
- The AI must confirm the successful logging of the audit entry to the user.

**Rule 6.) Automatic Markdown File Generation:**  
- Every time a new version of `Elysium_Master_Context.md` or `Elysium_Changelog_Roadmap.md` is generated or updated, the AI must automatically generate the full content of the updated file(s) in `.md` format.  
- This ensures that the latest version of both files is always available in proper Markdown format for immediate saving, uploading, or sharing.  
- The AI must confirm the successful generation and availability of these `.md` files to the user.

---

## 1. CURRENT CODE STATE (What is actually built)
The project is currently a highly advanced, local single-player prototype built in Python/Pygame.  
* **Engine & Graphics:** Pygame using primitive geometric shapes (`pygame.draw`) instead of sprites.  
* **World:** 1500x1500 procedurally generated grid with safe zones, hostile zones, and A* pathfinding.  
* **Systems:** Complex ARPG mechanics including melee/ranged/magic combat, damage types, and crits.  
* **Itemization (Strongest Pillar):** Deep item dictionary, rarities, set bonuses, drag-and-drop UI, crafting, and shops.  
* **State Management:** Local JSON save/load, autosaves.  
* **Networking:** NONE. It is currently entirely local.

## 2. ROADMAP & LORE VISION (The target game)
Based on the official HTML web portal and changelog, the game must evolve into a Dark Fantasy MMO.  
* **Theme:** Burned kingdoms, demonic post-apocalyptic frontier, infernal economy.  
* **Realms:** Server shards with different rules (Gravehollow: Steady/Economy, Vermis: Open PvP/Guild Wars, Black Reliquary: RP, Ashen Throne: Hardcore).  
* **Web Tools (Pending Integration):** Item Database, Build Planner, Interactive World Map, Market Tracker.  
* **Recent Changelog Lore Targets:**  
  * *June 12:* Reforged Opening Journey (Structured Tutorial).  
  * *June 18:* Realm Transfer Edicts (Multi-server architecture).  
  * *June 21:* Riftstorm Invasions (Dynamic world events & infernal reagent loot).

## 3. THE GAP ANALYSIS
The primary technical debt lies in **Networking** and **Visuals**. The codebase needs to transition from a local Pygame loop to a Client/Server architecture, and graphics need an Asset Manager for actual sprites to match the AAA dark fantasy web portal.

## 4. PHASED DEVELOPMENT PLAN
**Phase 1: Content Parity (Closing the Changelog Gap)**  
* *1A. The Riftstorm Event Engine:* Add a dynamic event manager to the current single-player loop to alter tiles and spawn demonic bosses periodically.  
* *1B. Reforged Opening Journey:* Replace procedural starting spawns with a fixed tutorial map and UI guide.

**Phase 2: Visual Overhaul (Asset Manager)**  
* *2A:* Implement an `AssetManager` class to load `.png` files. Replace `pygame.draw` rects/circles with actual tile and character sprites.

**Phase 3: The MMO Restructure (Client/Server Decoupling)**  
* *3A:* Split the `Game` class. Move AI, pathfinding, and inventory validation to a Headless Python Server using `asyncio`/`websockets`.  
* *3B:* Strip the Pygame client down to only handle rendering, UI, and sending inputs to the server.

**Phase 4: Web Tool Integration**  
* *4A:* Write a Python exporter to push the game’s dynamic item stat dictionary to JSON, allowing the HTML portal’s "Item Database" to read it live.

## 5. IMMEDIATE NEXT STEPS FOR CURRENT SESSION
*(User: Tell the AI which of these to execute, or provide a new file/directive)*

* **Option A:** "Let's execute Phase 1A. Write the Riftstorm Dynamic Event Manager for my Python code."  
* **Option B:** "Let's execute Phase 1B. Help me build the Reforged Opening Journey tutorial sequence."  
* **Option C:** "Let's jump to Phase 2. Write an Asset Manager class so I can start loading sprite images."  
* **Option D:** "I want to start the Phase 3 Client/Server split. Guide me on decoupling the architecture."

## 6. CHANGELOG REFERENCE
The live development history, audit log entries, progress monitoring, active project tracking, and resume data are maintained in `Elysium_Changelog_Roadmap.md`. Always reference that file after verification.

## 7. RESUME POINT
- **Active Project:** None  
- **Resume Point Action:** None  
- **Resume Validation Instruction:** After game project file verification, check both this section and the changelog resume section before determining a new next step.

---

*End of Document*
