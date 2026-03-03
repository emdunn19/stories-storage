# Jellyfish Demo Story Storage

Shared story library for the Jellyfish Demo Override Chrome extension. Each `.json` file in the `stories/` directory is a demo story that syncs automatically to everyone's extension.

## Setup (one-time)

### 1. Get a GitHub Personal Access Token

1. Go to https://github.com/settings/tokens?type=beta
2. Click **Generate new token**
3. **Token name**: `jellyfish-demo-sync`
4. **Expiration**: 90 days (or longer)
5. **Repository access**: select **Only select repositories**, then pick **stories-storage**
6. **Permissions** > **Repository permissions** > **Contents**: set to **Read-only**
7. Click **Generate token** and copy it immediately

### 2. Configure the extension

1. Open the Jellyfish Demo Override extension popup
2. Click the gear icon (top right) to open **Settings**
3. Scroll down to **Story Sync**
4. Fill in:
   - **Repository URL**: `https://github.com/emdunn19/stories-storage`
   - **Directory Path**: `stories`
   - **Personal Access Token**: paste your token
   - **Sync Interval**: pick how often to auto-sync (default: 1 hour)
5. Click **Save**, then **Sync Now** to pull stories immediately

Shared stories will appear in Play Mode with a purple **Shared** badge.

## Adding a story

### Option A: Export from the extension (recommended)

1. Build your demo story locally in the extension (capture requests, configure intercepts, test it)
2. Switch to **Config Mode** > **Manage Stories**
3. Make sure the story has a **name** and **description** (click Edit if not)
4. Click the **export icon** (arrow) next to the story — this copies the story JSON to your clipboard
5. Go to https://github.com/emdunn19/stories-storage/tree/main/stories
6. Click **Add file** > **Create new file**
7. Name it something descriptive: `enterprise-fintech-500.json`
8. Paste the JSON from your clipboard
9. Click **Commit changes**

Everyone's extension will pick it up on their next sync.

### Option B: Create the file manually

Create a `.json` file in the `stories/` directory. The file must be a single story object (not an array) with these required fields:

```json
{
  "id": "unique-story-id",
  "name": "Enterprise Fintech - 500 Engineers",
  "description": "Demo story for enterprise fintech customers with 500+ engineers",
  "tags": ["enterprise", "fintech"],
  "intercepts": [
    {
      "id": "intercept-1",
      "name": "Mock allocations endpoint",
      "urlPattern": "/api/v1/allocations*",
      "method": "GET",
      "statusCode": 200,
      "responseBody": "{\"results\":[]}",
      "enabled": true,
      "createdAt": "2026-01-01T00:00:00Z",
      "updatedAt": "2026-01-01T00:00:00Z"
    }
  ],
  "createdAt": "2026-01-01T00:00:00Z",
  "updatedAt": "2026-01-01T00:00:00Z",
  "visibility": "shared"
}
```

## Updating a story

Edit the `.json` file on GitHub and commit. The change will sync to everyone on their next interval or when they click **Sync Now**.

## Removing a story

Delete the `.json` file from the `stories/` directory. On the next sync, the story will be removed from everyone's extension. Any local private stories are never affected.

## File naming conventions

- Use lowercase with hyphens: `mid-market-saas-200.json`
- Include the customer profile or use case in the name
- One story per file

## How sync works

- The extension reads all `.json` files in the `stories/` directory via the GitHub API
- Shared stories are merged with local private stories — your private stories are never modified or deleted
- If a shared story is removed from the repo, it's removed from your extension on the next sync
- The sync runs automatically on the interval you configured, plus whenever you click **Sync Now**
- All API calls go through the extension's service worker — your PAT never touches the page

## Repo structure

```
stories-storage/
  README.md
  stories/
    enterprise-fintech-500.json
    mid-market-saas.json
    startup-ai-team.json
```
