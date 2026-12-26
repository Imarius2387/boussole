# KAIRO WHY — shared ChatGPT / Claude pilot
State: foundation prepared; no 3D feature implemented. This is a new bounded module of existing KAIRO. Preserve the recovery branch, master, current user data, existing CLAUDE.md and existing application. AI-HQ remains central, no duplication of global agency.

## Same instructions in both private projects
Paste the Universal Bootstrap Loader from the exact pinned AI-HQ commit (see .aihq/AIHQ_LOCK.json). Add this project-specific paragraph:
> KAIRO WHY is governed by AI-HQ. Use Imarius2387/boussole, integration branch feat/kairo-why, coordination branch aihq/why-state. Load the shared Git state and private Drive Source Index, KAIRO WHY brief and Finance trial files. Treat WHY as GREENFIELD, KAIRO integration as CONTINUATION/RECOVERY. Route implementation to Codex or Claude Code depending on availability, run the same continuity CLI and tests, work on reserved task branches, and preserve the exact remote checkpoint when switching. No production data, no master merge, no spending. Render a working preview at each functional milestone. If you cannot access Git or Drive, state the blocker and route to an authorized executor. Do not reproduce global AI-HQ agents in either chat.

Sources: AI-HQ Source Index, project brief, Finance trial HTML and autotest JSON (private project upload/Drive only). No raw personal references in Git. Google Drive project connector access differs by provider and must be checked. Never require public sharing. Configure GitHub access for each coding runtime independently, with least permissions. Clone/select the same repo in both; separate clones or worktrees. Select feat/kairo-why, not master. Use the same user-approved references and pinned tools. Do not assume ChatGPT Project instructions are copied into Codex or Claude Code; repo AGENTS.md and CLAUDE.md carry the actual coding rules.

## Commands (from checked-out integration branch)
```sh
python interop/doctor.py
python -m unittest discover -s interop/tests -v
node --test tests/kairo-v2-migration.test.js
python interop/continuity.py --state-branch aihq/why-state status
```
Read pinned AI-HQ project-os/provider-continuity.md for exact claim/checkpoint/review. First task WHY-001: derive the integration contract (existing life areas/goals/project/agenda + Finance adapter), read-only analysis and synthetic inputs, no changes to app.js or database. Start a task branch from the latest integration branch:
```sh
git fetch origin
git switch -c feat/why-001 origin/feat/kairo-why
git push -u origin feat/why-001
python interop/continuity.py --state-branch aihq/why-state claim WHY-001 --provider codex --branch feat/why-001
```
Use claude-code instead of codex if starting there. Record returned token privately in session (a fencing identifier, not authentication). Commit and normal push small checkpoints, then use checkpoint --mode PAUSED to switch. Other provider claims same branch and checks out exact commit. On quota interruption where no final command ran, prior pushed checkpoint is the only proven recoverable point; recover requires confirming old executor stopped. No automatic quota monitoring or cross-account invocation. Actual ChatGPT ↔ Claude account smoke test remains to do. Never start overlapping work, use paths and separate task branches.

## Next milestones
G0 interface contract and safety gate; G1 two parallel workstreams (3D scene, synthetic finance timeline) after contract independently reviewed and integrated; G2 integration/preview and quality; later personalized private asset import and photoreal evaluation. The model V2 and finance engine require verification before real data. Original app and SQL unchanged.
## Capability and cost
Local Python and Git plus Node tested; Codex/Blender executables found but runtime sign-in/skills not verified; Claude Code absent in this execution environment. Superpowers optional: install separately from official provider marketplace if available, verify matching version and skill invocation. No paid API or remote GPU. Verify native adapter discovery; if unavailable use pinned charter as instructions with same acceptance tests. Browser/Playwright and 3D engine compatibility are future G0/G1 checks, not installed or validated here.
