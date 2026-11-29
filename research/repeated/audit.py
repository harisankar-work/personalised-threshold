"""Read authorized supplementary exports and validate the study panel."""
from pathlib import Path
import hashlib

import pandas as pd

FILES = {"respondent":"respondents.csv", "ad":"advertisements.csv",
         "session":"sessions.csv", "response":"ad_responses (1).csv"}
OUTCOMES = ["intrusiveness_score", "discomfort_score", "relevance_score", "acceptability_score",
            "trust_score", "avoidance_intent", "product_selected_binary"]
PRE = ["privacy_concern", "personalization_preference", "data_sharing_willingness",
       "product_interest", "product_involvement"]
LEVELS = tuple("ABCDE")
EXPECTED_SOURCES = [(0,0,0),(1,0,0),(0,1,0),(0,0,1),(1,1,1)]


def load(data_dir):
    paths = {key: Path(data_dir)/name for key, name in FILES.items()}
    before = {key:hashlib.sha256(path.read_bytes()).digest() for key,path in paths.items()}
    base, ads, sessions, responses = (pd.read_csv(paths[key]) for key in FILES)
    assert (len(base),len(ads),len(sessions),len(responses)) == (150,25,150,750)
    assert all(frame[key].notna().all() and frame[key].is_unique for frame,key in
               [(base,"respondent_id"),(ads,"ad_id"),(sessions,"session_id")])
    assert sessions.respondent_id.is_unique and sessions.assignment_slot.is_unique
    assert base.consent_given.eq("I agree to take part").all()
    assert base.eligible_18plus.eq("Yes").all() and base.prior_amlbt_participation.eq("No").all()
    assert base.is_pilot.eq(0).all()
    assert not responses.duplicated(["session_id","presentation_order"]).any()
    assert ads.groupby(["creative_family_id","personalization_level"]).size().eq(1).all()
    for level, sources in zip(LEVELS, EXPECTED_SOURCES, strict=True):
        cards = ads[ads.personalization_level.eq(level)]
        assert len(cards)==5 and cards.disclosure_present.eq(1).all()
        for key,value in zip(["uses_location_context","uses_browsing_history","uses_purchase_history"],sources):
            assert cards[key].eq(value).all()
        assert cards.number_of_data_sources.eq(sum(sources)).all()

    rows = responses.merge(sessions[["session_id","respondent_id","wave","attention_check_passed",
            "final_count_check","final_count_check_passed"]], on=["session_id","respondent_id","wave"], validate="many_to_one")
    rows = rows.merge(base[["respondent_id",*PRE[:3],"attention_check_passed"]],
                      on=["respondent_id","attention_check_passed"],validate="many_to_one")
    rows = rows.merge(ads[["ad_id","creative_family_id","personalization_level"]],
                      on=["ad_id","creative_family_id","personalization_level"],validate="many_to_one")
    assert len(rows)==750
    assert rows.groupby("respondent_id").size().eq(5).all()
    for key in ["creative_family_id","personalization_level","presentation_order"]:
        assert rows.groupby("respondent_id")[key].nunique().eq(5).all()
    for key in ["creative_family_id","presentation_order"]:
        assert rows.groupby([key,"personalization_level"]).size().eq(30).all()
    for field in [*OUTCOMES[:-1], *PRE, "intrusion_interfering","intrusion_distracting","surveillance_score"]:
        assert rows[field].isin(range(1,8)).all()
    assert rows.product_selected_binary.isin([0,1]).all()
    for high, rating in [("high_intrusion","intrusiveness_score"),("high_discomfort","discomfort_score")]:
        assert rows[high].eq(rows[rating].ge(6)).all()
    assert rows.final_count_check.astype(str).eq("5").eq(rows.final_count_check_passed.eq(1)).all()
    rows["excluded"] = rows.attention_check_passed.eq(0) & rows.final_count_check_passed.eq(0)
    assert rows.excluded.sum()==10
    assert before == {key:hashlib.sha256(path.read_bytes()).digest() for key,path in paths.items()}
    audit={"respondents":150,"exposures":750,"families":5,"variants":25,"retained":148,
           "retained_exposures":740,"single_check_failures_retained":11,"double_failures_excluded":2,
           "balanced_cell_n_before_exclusion":30,
           "missing_counts": {key:{col:int(n) for col,n in data.isna().sum().items() if n}
                              for key,data in zip(FILES, (base,ads,sessions,responses))}}
    return rows, audit
