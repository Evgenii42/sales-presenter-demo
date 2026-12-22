# Design

A manifest is built from actual rendered video DOM of the current Nikita snapshot. Resolve author media to immutable Git SHA URLs, common media to hashed Pages URLs. Extract/probe each source to generate a light poster, real duration and SHA256. No movie src until explicit Watch or a time deep link. Only one video plays at a time. Notes are local, keyed by scene and content SHA; prior versions remain available when the manifest updates. Export is explicit TXT/clipboard. No external comment service or credentials.
