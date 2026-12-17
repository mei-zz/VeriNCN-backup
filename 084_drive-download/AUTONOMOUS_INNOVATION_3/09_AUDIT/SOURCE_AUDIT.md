# Source Audit — Initial Snapshot

- Local project identity: Git root `E:\\我的资料库\\Documents\\Downloads\\DCDLP-main`; HEAD `5da7af3d282f437b128a0ef8fb7f2e3503a9c74`; origin is the expected project repository.
- Remote runtime root `/home/ubuntu/lchr_v2` contains DCDLP source and a manifest identifying DCDLP-main. The deployment has no .git directory, so no remote commit can be asserted.
- The V34A scoped source hashes match the frozen manifest and stage-0 dependency manifest; R-HSPE immutable checks pass. Its SOURCE_HASHES record notes the DSR V32 runner is not deployed and is not needed for V34A.
- Existing dirty/untracked files in the Git root predate this autonomy directory; they were preserved.
- Credentials are used only in memory for SSH authentication; no values are printed, saved, or committed.

At completion, record local/remote runner hashes, config/split/cache/checkpoint hashes, result bundle digest, and any unexplained mismatch.

