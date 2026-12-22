# Design

Only the existing explicit client-button handler changes. Use the current screen's available bounds, keeping finite negative monitor origins. Retain the existing maximum content size while reserving space for browser chrome on smaller screens. Pass initial coordinates to window.open; when a new same-origin window reports outer dimensions, align its outer bottom and right edges with the work area before navigating it. If the browser rejects positioning, the normal client URL still opens. No timers, polling, permissions, background movement or global z-order control are added.

The retained-handle path returns before geometry is calculated. A named window already showing the same client URL is not moved again. The owner can move or resize it manually. Browsers may adjust or ignore requested bounds; this is positioning within the available desktop, not guaranteed off-screen placement.
