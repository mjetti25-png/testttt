_apis/build/builds?minTime=2026-01-01&statusFilter=completed&resultFilter=succeeded&deletedFilter=includeDeleted&$top=5000&api-version=7.0
            "type": "PL1" if r["definition"]["id"] in PL1_IDS else "PL2" if r["definition"]["id"] in PL2_IDS else "Other",
