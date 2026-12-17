# Enron native-information CPU audit

No model training, historical data or historical test access. The post-85% event members are stored but never expanded to pair labels or scored in this audit.

## Timestamp reconstruction

```json
{
  "event_count": 10883,
  "unique_timestamps": 10788,
  "collision_timestamp_groups": 94,
  "maximum_event_multiplicity_at_timestamp": 3,
  "singleton_timestamp_event_count": 10694,
  "singleton_timestamp_event_fraction": 0.982633465037214,
  "timestamp_stats_scope": "timestamps only across source, including reserved suffix; no reserved members/pair labels inspected",
  "inspected_event_scope": "timestamp <= 85th-percentile cutoff",
  "inspected_events": 9251,
  "inspected_size_ge2_events": 8903,
  "inspected_singleton_timestamp_size_ge2_reconstructed": 8725,
  "reconstruction_condition": "Source native event count is known; singleton grouping assumption. Endpoint-union equality does not prove injectivity of timestamped pairs without event-count/size metadata.",
  "fraction_of_inspected_size_ge2_proved_reconstructed": 0.9800067393013591,
  "inspected_singleton_node_events": 348,
  "collision_uniqueness_status": "NOT_PROVED; no NP clique cover or unsupported noninvertibility claim"
}
```

## Observation operators

- **binary_aggregate**: Only union of pairs is retained; grouping, multiplicity and temporal order can be lost. Exact loss on real data requires separate collision/trade proof.
- **weighted_aggregate**: Pair co-occurrence counts retained, event partition and timing can still be ambiguous. Counts alone do not establish the mechanism.
- **time_binned**: Retains pair records per bin; grouping may be ambiguous within bin. No new coarse-bin width is tuned or evaluated here.
- **full_timestamp**: CONDITIONAL reconstruction only: if it is externally known that exactly one native event of size >=2 occurred at a timestamp, its clique-edge endpoint union recovers that node set. Native event-count metadata is side information. Plain timestamped pairs alone do not establish this singleton grouping: one triple and three dyadic events can have the same pair projection. Singleton-node events are invisible. Collision uniqueness is unresolved here.

## Prospective sample feasibility

```json
{
  "train": {
    "history_events": 5442,
    "window_events": 2177,
    "history_nodes": 133,
    "history_unique_pairs": 1111,
    "window_unique_pairs": 785,
    "first_appearance_pairs": 296,
    "warm_start_first_appearance_pairs": 276,
    "cutoff_history": 63117921000000,
    "cutoff_end": 63127999248000,
    "features_scope": "events at or before history cutoff only",
    "labels_scope": "new pairs in this window absent from all history; duplicates collapsed",
    "future_after_85_processed": false
  },
  "discovery": {
    "history_events": 7619,
    "window_events": 1632,
    "history_nodes": 140,
    "history_unique_pairs": 1407,
    "window_unique_pairs": 696,
    "first_appearance_pairs": 280,
    "warm_start_first_appearance_pairs": 280,
    "cutoff_history": 63127999248000,
    "cutoff_end": 63140044989000,
    "features_scope": "events at or before history cutoff only",
    "labels_scope": "new pairs in this window absent from all history; duplicates collapsed",
    "future_after_85_processed": false
  },
  "feasibility": {
    "train_minimum": 100,
    "discovery_minimum": 80,
    "train_observed": 276,
    "discovery_observed": 280,
    "pass_gate": true,
    "meaning": "predeclared resource/trainability screen, not a statistical significance or efficacy criterion",
    "neural_training_authorized_by_gate": false
  }
}
```

This stage does not establish predictive benefit or novelty. The endpoint-union check is conditional on source event-count side information; it does not establish injectivity of plain timestamped pairs. Any claim about information recoverability must state whether native event counts and event-size multisets are supplied to the observation operator. Group identity is not a new algorithm. Cold-start/new-pair scarcity cannot be repaired by mixing repeated-pair forecasting into this task.
