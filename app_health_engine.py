def compute_subsystem_strains(row, df_hist, reg_cfg, stage_mult):
    def norm_strain(val, col, higher_is_worse=True):
        if col not in df_hist.columns:
            return 20.0
        s = pd.to_numeric(df_hist[col], errors="coerce").dropna()
        mu, sd = s.mean(), max(s.std(), 1e-5)
        z = (val - mu) / sd if higher_is_worse else (mu - val) / sd
        raw_pct = np.clip(25.0 + z * 23.0, 0.0, 98.0)
        return raw_pct

    # 1. Cardiovascular Load (SysBP + subtle coupling from fragmented sleep)
    cardio = norm_strain(row.get("SysBP", 120), "SysBP", True) * reg_cfg["sys_w"] * stage_mult

    # 2. Environmental & Respiratory Load (AQI)
    env_resp = norm_strain(row.get("aqi", 100), "aqi", True) * reg_cfg["env_w"] * stage_mult

    # 3. Fragmented Recovery Deficit: 60% TotalSleep hours + 40% SleepQual (captures nocturia interruptions)
    sleep_dur_strain = norm_strain(row.get("TotalSleep", 7.0), "TotalSleep", False)
    sleep_qual_strain = norm_strain(row.get("SleepQual", 4.0), "SleepQual", False)
    recovery = (0.60 * sleep_dur_strain + 0.40 * sleep_qual_strain) * reg_cfg["rec_w"] * stage_mult

    # 4. Mobility & Hydration Balance
    mobility = norm_strain(row.get("Hydration", 2.4), "Hydration", False) * reg_cfg["mob_w"] * stage_mult

    # 5. Musculoskeletal & Lumbar Pain Load (elevated first-class driver + sleep-disruption coupling)
    pain_val = float(row.get("Pain", 0))
    pain_base = norm_strain(pain_val, "Pain", True) if pain_val > 0 else 10.0
    nocturnal_pain_penalty = 15.0 if (pain_val >= 2 and float(row.get("SleepQual", 4.0)) <= 3.0) else 0.0
    musculoskeletal = (pain_base + nocturnal_pain_penalty) * reg_cfg["aut_w"] * stage_mult

    # 6. Acute Autonomic Stress (Sudden Stress events)
    autonomic = (float(row.get("sudden stress", 0)) * 55.0) * reg_cfg["aut_w"] * stage_mult

    strains = {
        "Cardiovascular Load": round(float(np.clip(cardio, 0, 100)), 1),
        "Recovery & Fragmentation": round(float(np.clip(recovery, 0, 100)), 1),
        "Lumbar & Pain Load": round(float(np.clip(musculoskeletal, 0, 100)), 1),
        "Environmental & Respiratory": round(float(np.clip(env_resp, 0, 100)), 1),
        "Mobility & Hydration": round(float(np.clip(mobility, 0, 100)), 1),
        "Autonomic Stress": round(float(np.clip(autonomic, 0, 100)), 1),
    }
    bottleneck = max(strains, key=strains.get)
    return strains, bottleneck, strains[bottleneck]
