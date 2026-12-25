# Extras: what the deleted scenes add

The theatrical cut of *Love Actually* gives 26 relationships among 24 characters. Deleted scenes, DVD/Blu-ray extras and a fan-made extended edition add or deepen others. This folder records those changes as data, with the origin of each one and a schema.

## Files

- `relationships.extended.json`: 26 characters and 30 relationships. Each relationship has a `status`: `theatrical` (unchanged), `enhanced` (in the theatrical cut and deepened by extras) or `new` (absent from the theatrical cut).
- `schema/relationships.schema.json`: JSON Schema (draft 2020-12) for the data file.
- `validate.py`: checks the data against the schema, checks that every edge points to a real character and source, and checks that the summary counts match.

## The diff

| Status | Count |
|---|---|
| Unchanged (theatrical) | 19 |
| Enhanced by extras | 7 |
| New in extras | 4 |

The original map recorded 24 pairs. Six pairs are new to the map. Two of those, Karen and her son Bernard and Sarah and her brother Michael, already exist in the film. Only four are new to the story. Excluding fan edits removes the Mia–Mark connection and leaves 29 ties. Keep existing relationships when their extra context is filtered out.

### New relationships

| Pair | Type | What it adds | Origin |
|---|---|---|---|
| Headmistress and Geraldine | Romance | The film's only same-sex couple; Geraldine is terminally ill and dies before the concert | DVD deleted scene, press reports |
| Karen and Headmistress | School | Karen is called in over Bernard's essay; at the concert she gives the condolence speech | DVD deleted scene, press reports |
| Bernard and Headmistress | School | Bernard's rude Christmas wish starts the subplot | DVD deleted scene, press reports |
| Mia and Mark | Work | They handle artwork for the Christmas exhibition at the gallery | Fan edit |

### Enhanced relationships

| Pair | What it adds | Origin |
|---|---|---|
| Karen and Bernard | Extended opening where they discuss the nativity play | Fan edit |
| Sam and Joanna | The airport dash was meant to be a gymnastic stunt sequence | Deleted scene (press) |
| Sarah and Michael | Hospital scene recalling their dad and the Christmas pudding | Deleted scene (press), fan edit |
| Daniel and Sam | Longer bench and bedroom scenes; singing along to "Joanna" | Fan edit |
| Karen and Daniel | Karen recommends racy websites featuring Claudia Schiffer | Fan edit |
| Harry and Mia | They visit Mark's gallery together | Fan edit |
| John and Judy | Conversation about Christmas presents on set | Fan edit |

## Origin and confidence

Each non-theatrical relationship lists its evidence as a `kind` and a `source_id` that points into the `sources` array. `confidence` is `high` where several press reports agree on a deleted scene (the headmistress storyline) and `medium` where the claim rests on one source or on a fan edit.

There is no official director's cut. The fan edit is a community project built from deleted footage, so its additions are not canon. They are marked `fan_edit` so you can filter them out.

## The headmistress subplot

Anne Reid played the headmistress and Frances de la Tour played her partner Geraldine. The storyline depended on the scene where Karen is called in over her son's essay. When that scene was cut, the headmistress scenes lost their link to the rest of the film. See `cut_subplots` in the data file.

## Validate

```
pip install jsonschema
python validate.py
```

## Caveats

- Relationship types are one reader's judgment, with one primary type per pair.
- Press reports describe the scenes second-hand; no source here is the footage itself.
- Sources are dated 2021 to 2026. Some are tabloid coverage.
- The expanded matrix and diff images are not committed. Rebuild them from the JSON.
