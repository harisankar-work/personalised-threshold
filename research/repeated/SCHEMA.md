# Supplementary input schema and model feature manifest

Place the four authorized original CSVs in a directory outside the checkout. Use the source filenames below. Use the field protocol held by the research team for exact instrument wording and consent version details. The public analysis has no person-level output.

| File | Grain and join | Fields read for this package |
| --- | --- | --- |
| respondents.csv | One row per respondent_id | Consent text, eligible_18plus, prior_amlbt_participation, is_pilot, attention_check_passed. Pre-exposure 1–7 ratings privacy_concern, personalization_preference and data_sharing_willingness. |
| advertisements.csv | One row per ad_id. Each creative_family_id is crossed with each personalization_level. | uses_location_context, uses_browsing_history, uses_purchase_history are binary flags. Here location_context means approximate city only. number_of_data_sources is the flag count. disclosure_present is 1 for all cards. |
| sessions.csv | One row per session_id joined to respondent_id and wave | assignment_slot for uniqueness, attention_check_passed and final_count_check_passed (0/1), final_count_check raw value. Two failures exclude the whole session. |
| ad_responses (1).csv | One row per session_id × presentation_order, joined on respondent_id, ad_id, family and condition | Five integer positions. Intrusiveness, discomfort, relevance, acceptability, trust, surveillance and avoidance scores are 1–7; product_selected_binary is a study shortlist. high_intrusion and high_discomfort must equal the associated rating ≥6. intrusion_interfering and intrusion_distracting are adapted 1–7 items. intrusiveness_composite is the exported rounded three-item mean. product_interest and product_involvement are pre-exposure 1–7 category-specific ratings. |

Full CSVs can include optional demographics, permissions attitudes, text, post-exposure preferences and administrative metadata. The audit reports missing counts, while analyses use the named fields above. No feedback text, timestamp, administrative ID, row or prediction is emitted. Consent flags in a CSV are not verification of what terms were administered.

## Model inputs and encoding

The published relevance artifact uses B, C, D and E indicators with generic A as reference, followed by the five centered numeric ratings listed in this order.

1. Privacy concern.
2. Personalization preference.
3. Data-sharing willingness.
4. Product-category interest.
5. Product-category involvement.

Each rating is shifted by 4, then the evaluation uses a training-only StandardScaler and Ridge alpha 20. At runtime the fit scaler is folded into the coefficients. Out-of-range or missing input gives observed population relevance. The exploration is limited to declared comparable shopping-ad scenarios. A person’s willingness-to-share rating is distinct from actual permission for data use.

The evaluated logistic classifiers used the same additive inputs with C = 0.2 and the fixed 0.25 diagnostic cutoff. Individual risk and post-exposure ratings do not drive production selection. A/B/C/D/E are study labels and correspond to L0/L1/L2/L3/L4. The marketer planner's A–E strategy options are distinct.
