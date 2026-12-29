# Use Jinkō through MCP

1. If a check requires sign-in, ask the user to sign in and retry that check.
2. Use the project ID the user selected. If they gave a name, use
   `list_projects` to resolve it. If they gave no project or the name is
   ambiguous, show the choices from `list_projects` and ask them to choose.
3. Run `check_authentication` with that `project_id`. Then run
   `get_project_items` with the same `project_id` and `first=1`. Continue once
   both checks succeed. An empty item list is a valid read. If a check fails,
   report the check and the project it could not verify.

Read the requested skill. Use its SDK examples to identify the Jinkō operations
and find the MCP tools by resource and operation. Follow the skill's rules,
defaults, and checks for reads and changes. If a step needs an unavailable tool
or local code, tell the user which step is blocked and where the work stopped.
