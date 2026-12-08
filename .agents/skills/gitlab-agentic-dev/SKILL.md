---
name: gitlab-agentic-dev
description: Comprehensive workflow guide and best practices for autonomous and agentic software development using GitLab MCP tools, CI/CD pipeline diagnostics, branch management, merge requests, issues, and code reviews.
license: MIT
metadata:
  author: Antigravity
  keywords:
    - gitlab
    - mcp
    - agentic development
    - ci-cd
    - merge requests
    - pipelines
    - issue tracking
---

# GitLab Agentic Development Skill

This skill equips agents with end-to-end workflows and architectural patterns for autonomous, high-reliability software development on **GitLab** using the Model Context Protocol (MCP) server suite (`@yoda.digital/gitlab-mcp-server` / `@therealchristhomas/gitlab-mcp-server` / official GitLab MCP) and the `glab` CLI.

---

## 1. Core Architecture & Available Surface Areas

The primary GitLab MCP server exposes **86 typed, schema-validated tools** categorized across 10 functional domains:

1. **Repositories & Project Discovery**: `search_repositories`, `get_project`, `create_project`, `fork_project`, `update_project`.
2. **Files & Trees**: `get_file_contents`, `create_file`, `update_file`, `delete_file`, `create_commit` (multi-file atomic commits), `get_repository_tree`, `get_raw_file`.
3. **Branches & Protected Rules**: `list_branches`, `create_branch`, `delete_branch`, `get_branch`, `protect_branch`, `unprotect_branch`.
4. **Issue Tracking & Work Items**: `list_issues`, `get_issue`, `create_issue`, `update_issue`, `create_issue_note`, `list_issue_discussions`.
5. **Merge Requests (MR)**: `list_merge_requests`, `get_merge_request`, `create_merge_request`, `update_merge_request`, `merge_merge_request`, `rebase_merge_request`, `get_merge_request_diffs`, `create_merge_request_note`, `create_merge_request_discussion`.
6. **CI/CD Pipelines & DevOps**: `list_pipelines`, `get_pipeline`, `create_pipeline` (trigger), `retry_pipeline`, `cancel_pipeline`.
7. **Jobs & Diagnostic Logs**: `list_jobs`, `get_job`, `get_job_logs` (trace log retrieval for debugging failed tests/builds), `retry_job`, `cancel_job`.
8. **Releases & Tags**: `list_tags`, `create_tag`, `list_releases`, `create_release`, `update_release`.
9. **Wikis**: `list_wikis`, `get_wiki`, `create_wiki`, `update_wiki`.
10. **Groups, Members & Labels**: `list_groups`, `get_group_members`, `list_labels`, `create_label`, `list_milestones`.

---

## 2. Configuration & Authentication

### Global MCP Server Setup (`~/.gemini/config/mcp_config.json`)

```json
{
  "mcpServers": {
    "gitlab": {
      "command": "npx",
      "args": ["-y", "@yoda.digital/gitlab-mcp-server"],
      "env": {
        "GITLAB_PERSONAL_ACCESS_TOKEN": "${GITLAB_PERSONAL_ACCESS_TOKEN}",
        "GITLAB_API_URL": "https://gitlab.com/api/v4",
        "GITLAB_READ_ONLY_MODE": "false"
      }
    }
  }
}
```

### Required Token Scopes
When generating a Personal Access Token (PAT) or Project Access Token in GitLab:
* `api`: Full read/write access to API (required for MRs, issues, pipelines, commits).
* `read_repository` & `write_repository`: For Git operations.
* `read_api`: Read-only queries if running in `GITLAB_READ_ONLY_MODE=true`.

For self-managed GitLab instances, point `GITLAB_API_URL` to:
`https://<your-gitlab-host>/api/v4`

---

## 3. Agentic Development Lifecycle

Autonomous agents follow this 5-stage closed loop when executing tasks on GitLab:

### Phase 1: Context Acquisition & Issue Ingestion
1. Search or fetch the target issue:
   ```json
   { "project_id": "group/repo", "issue_iid": 42 }
   ```
2. Read issue specifications, acceptance criteria, and discussion comments.
3. Inspect repository structure via `get_repository_tree` to identify relevant files.

### Phase 2: Autonomous Branch Creation
1. Verify the default branch (usually `main` or `master`).
2. Create a standardized feature or bugfix branch:
   - Feature: `feat/issue-<id>-<short-description>`
   - Bugfix: `fix/issue-<id>-<short-description>`
3. Call `create_branch`:
   ```json
   {
     "project_id": "group/repo",
     "branch": "feat/issue-42-oauth-integration",
     "ref": "main"
   }
   ```

### Phase 3: Code Implementation & Atomic Commits
1. Fetch file contents using `get_file_contents`.
2. For multiple file updates, prefer atomic multi-file commits (`create_commit`) rather than single file updates:
   ```json
   {
     "project_id": "group/repo",
     "branch": "feat/issue-42-oauth-integration",
     "commit_message": "feat(auth): implement gitlab oauth provider\n\nCloses #42",
     "actions": [
       { "action": "update", "file_path": "src/auth/provider.ts", "content": "..." },
       { "action": "create", "file_path": "tests/auth/provider.spec.ts", "content": "..." }
     ]
   }
   ```

### Phase 4: CI/CD Pipeline Monitoring & Self-Healing Loop
1. Trigger or fetch the latest pipeline for the branch:
   ```json
   { "project_id": "group/repo", "ref": "feat/issue-42-oauth-integration" }
   ```
2. Poll pipeline status until completed (`success`, `failed`, or `canceled`).
3. **If pipeline fails**:
   a. Call `list_jobs` for the pipeline ID to find the failed job ID.
   b. Call `get_job_logs` to retrieve the terminal trace log.
   c. Analyze the trace log to extract the exact compiler error, failed assertion, or lint error.
   d. Apply the fix commit to the branch.
   e. Call `retry_job` or `retry_pipeline`.
   f. Repeat until pipeline passes green.

### Phase 5: Merge Request (MR) & Review Flow
1. Create Merge Request:
   ```json
   {
     "project_id": "group/repo",
     "source_branch": "feat/issue-42-oauth-integration",
     "target_branch": "main",
     "title": "Resolve #42: Add GitLab OAuth provider",
     "description": "## Summary\nImplements GitLab OAuth provider with automated token refresh.\n\nCloses #42\n\n## Verification\n- [x] Unit tests passing in CI\n- [x] Type checking verified",
     "remove_source_branch": true,
     "squash": true
   }
   ```
2. Retrieve MR diffs via `get_merge_request_diffs` for self-audit.
3. Post progress summary in the issue notes (`create_issue_note`).

---

## 4. Complementary CLI: `glab`

The official GitLab CLI `glab` is also available for direct shell commands:

```bash
# Check authentication status
glab auth status

# Login with Personal Access Token
glab auth login --stdin <<< "$GITLAB_PERSONAL_ACCESS_TOKEN"

# View pipeline status
glab pipeline status

# View job trace log
glab job trace <job-id>

# View MR details
glab mr view <mr-id>

# Check CI lint on .gitlab-ci.yml
glab ci lint .gitlab-ci.yml
```

---

## 5. Security & Safety Rules

1. **Never commit secrets**: Do not hardcode API keys, access tokens, or credentials into repository files.
2. **Respect Protected Branches**: Never push directly to `main` or `master`. Always work through dedicated feature branches and Merge Requests.
3. **Read-Only Dry Runs**: When doing read-only audits or investigations, set `GITLAB_READ_ONLY_MODE=true` to eliminate accidental modification risks.
