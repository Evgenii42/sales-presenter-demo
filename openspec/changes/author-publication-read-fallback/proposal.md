# Restore published author content when anonymous GitHub reads fail

An actual screenshot showed the base U01 instead of saved author content. API 403 reproduced this for marial: the deployed author snapshot existed, but loadPublished discarded it. Final fallback already worked. Add a validated public raw branch read after API failure, then use the deployed snapshot of the requested workspace. Preserve publication CAS and all saved documents.
