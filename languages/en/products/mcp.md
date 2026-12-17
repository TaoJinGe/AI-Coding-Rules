## MCP servers
- Declare transport, capabilities, tools, resources and prompts per the actual Model Context Protocol version; use clear input/output schemas, distinguish reads from side effects and never invent capabilities.
- Minimize permissions and exposed data; validate inputs, paths, network targets and authorization; treat tool results as untrusted, retain user approval and auditability for risky actions.
- Verify actual client connection, handshake, discovery/calls, errors, timeout, cancellation, disconnect/reconnect; local stdio logs must not pollute protocol stdout; authenticate/isolate remote transport per its actual specification.
