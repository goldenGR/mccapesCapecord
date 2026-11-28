def getVoucheByID(ID, supabase):
    try:
        response = (
            supabase.schema("mccapes").table("vouches")
            .select("*")
            .eq("id", ID)
            .execute()
        )

        print("SUCCESS:", response)
        return (True, response)

    except Exception as e:
        # print("ERROR inserting vouch:", e)
        return (False, e)

def getVouchLeaderboard(supabase):
    try:
        response = (
            supabase.schema("mccapes")
            .rpc("get_vouch_leaderboard", {})
            .execute()
        )

        print("SUCCESS:", response.data)
        return (True, response.data)

    except Exception as e:
        return (False, e)