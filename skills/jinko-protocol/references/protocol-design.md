# Protocol Design

## SDK Create Pattern

```python
model = client.get_model("cm-...")
arms = [
    {
        "armControl": None,
        "armIsActive": True,
        "armName": "iv_low_dose",
        "armOverrides": [
            {"key": "Dose", "formula": "1.0"},
            {"key": "route", "formula": "iv"},
        ],
        "armWeight": 1,
    },
    # po_mid_dose: the same keys, with "armControl": "iv_low_dose"
]
protocol = client.create_protocol_design(arms, model=model, folder=folder)
```

## SDK Create From CSV Pattern

`create_protocol_design_from_csv` sends one arm per row as native CSV. `arm` is required; `control`, `active`, and `weight` are optional. The SDK rejects rows without a usable `arm` value before it sends the create request.

A sample `arms.csv`, with the three arms of `assets/toy_protocol_arms.json`:

```csv
arm,control,active,weight,Dose,route
iv_low_dose,,true,1,1.0,iv
po_mid_dose,iv_low_dose,true,1,2.0,po
iv_high_dose,iv_low_dose,true,1,3.0,iv
```

```python
protocol = client.create_protocol_design_from_csv(
    csv_file_path="arms.csv", folder=folder
)
csv_content = protocol.export_csv()  # native CSV bytes of the latest revision
historical_csv = protocol.export_csv(revision=2)
```

## Editing An Existing Design's Arms

```python
protocol = client.get_protocol_design("pd-...")

arm = protocol.arms.get("iv_low_dose")
arm.set_override("Dose", "1.5")
arm.set_weight(2)

protocol.arms.create(
    "iv_new_dose",
    control="iv_low_dose",
    overrides={"Dose": "4.0", "route": "iv"},
    weight=1,
    active=True,
)
```

`protocol.arms.list()` and `protocol.arms.get(arm_id)` return `ProtocolArm` handles; `arm.delete()` removes an arm, and `arm.compare_to(other_arm_id)` (or `protocol.arms.compare_overrides(...)`) diffs overrides between two arms.
