import time

def submitVouch(
        voucher,
        vouchee, 
        message, 
        supabase, 
        is_unvouch=False, 
        verified=False, 
        messageID=None
    ):
    try:
        response = (
            supabase.schema("mccapes").table("vouches")
            .insert({
                "vouchee": vouchee,
                "voucher": voucher,
                "message": message,
                "is_unvouch": is_unvouch,
                "verified": verified,
                "messageID": messageID
            })
            .execute()
        )

        print("SUCCESS:", response.data)

        whoVouchedWhoWhen[(voucher, vouchee)] = time.time()
        print(whoVouchedWhoWhen)
        return (True, response.data)

    except Exception as e:
        # print("ERROR inserting vouch:", e)
        return (False, e)

whoVouchedWhoWhen = {
    
}