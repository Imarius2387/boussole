# Open-source Component Review — Cairo v2

These projects are candidates/reference implementations, not automatic dependencies.

## ActivityWatch/activitywatch
Potential use:
- desktop activity/time signals;
- app/window/browser activity aggregation;
- local-first time tracking patterns.

AI-HQ posture:
REFERENCE / potential integration.
Do not rebuild desktop activity detection inside Cairo if ActivityWatch can expose sufficient structured data.

## owntracks/android + owntracks/ios + owntracks/recorder
Potential use:
- mobile background location patterns;
- geofence/location event transport;
- privacy-aware location history architecture.

AI-HQ posture:
REFERENCE first.
Cairo's UX/data ontology remains its own; reuse patterns or integrate only if fit/security/maintenance justify it.

## binwiederhier/ntfy
Potential use:
- push notification transport;
- self-hosted notification channel;
- event-triggered reminders from backend services.

AI-HQ posture:
EVALUATE.
Compare against native local notifications and platform-native push before adding infrastructure.

## go-vikunja/vikunja
Potential use:
- mature task/project-management behaviors;
- recurrence and task-management UX patterns;
- possible interoperability.

AI-HQ posture:
REFERENCE, not replacement.
Cairo's differentiator is goal/time/context integration; importing a full task manager could increase complexity.

## iSoron/uhabits
Potential use:
- habit recurrence and streak behavior patterns.

AI-HQ posture:
REFERENCE for habit/routine UX only.

## Selection rule
For each candidate:
1. exact capability gap;
2. official/current maintenance;
3. license/security;
4. data ownership/privacy;
5. integration cost;
6. portability;
7. whether adopting it preserves Cairo's canonical data model.

Do not turn Cairo into a collection of loosely connected third-party apps.
Use external tools as sensors/services behind one Cairo data model.
