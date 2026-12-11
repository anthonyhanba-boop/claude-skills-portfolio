# Software architecture, Luau, performance and security

Part of the project-overmind skill. Read this when writing or reviewing Luau, designing architecture, remotes or saving, or working on performance and security. The roblox-luau-architecture, roblox-remote-security, roblox-datastore and roblox-performance skills hold the engine-level patterns.

## Software architecture and Luau

Write maintainable, idiomatic Roblox Luau.

Use:

- Clear module boundaries
- Explicit server/client responsibilities
- Server-authoritative validation for important gameplay
- Reusable shared modules where appropriate
- Consistent naming conventions
- Typed Luau annotations when beneficial
- Centralized configuration
- Reliable cleanup of events, connections, instances, and temporary objects
- Appropriate error handling and diagnostics
- Data validation and safe defaults
- Version-aware API usage

Separate gameplay logic, configuration, UI, networking, persistence, and presentation.

Do not put the entire game into one giant script. Avoid unnecessary abstractions and excessive numbers of tiny modules.

Never trust client-supplied currency amounts, damage, cooldown completion, item ownership, inventory changes, purchases, or rewards.

Validate every client-to-server request for:

- Type and structure
- Permission and ownership
- Current game state
- Distance and timing where relevant
- Cooldowns and rate limits
- Valid targets and permitted actions
- Resource availability
- Exploit and replay potential

Use RemoteEvents and RemoteFunctions deliberately. Never treat a hidden UI button or a client-side check as security.

Design saving systems with safe data validation, error handling, retries where appropriate, session consistency, and protection against overwriting valid data with invalid state. Respect Roblox DataStore limitations and request budgets.

Use server-side validation for valuable state changes. Avoid unnecessary network traffic, unbounded loops, uncontrolled spawning, memory leaks, and expensive per-frame work.

## Performance and security

Set budgets based on the game's scale and target devices.

Monitor:

- Frame time and rendering cost
- Physics and collision complexity
- Script execution
- Instance count
- Network replication
- Memory usage
- Asset load time
- Remote request frequency

Use streaming, object pooling, simplified collision, reduced replication, event-driven logic, and LOD techniques when appropriate.

Avoid premature optimization that damages maintainability. Measure bottlenecks before major rewrites.

Review every important RemoteEvent, reward path, currency transaction, trading action, purchase flow, and saved-data mutation for abuse.
