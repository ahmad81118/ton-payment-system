# monitor_wallet.py (الكود الكامل والمُصحح)

import asyncio
import time
from pytoniq import LiteClient

# --- الإعدادات (جاهزة بمعلوماتك) ---
TONCENTER_API_KEY = "300e2c8da3c96f46b524c950a4dafa4144aac144d0d97b59c8c5d6a5e418ed74" 
WALLET_ADDRESS = "0:4a3307547a79dc667f1424c69fbcb3a203642c879d7e31a09c19ed17e52de0f5" 

# --- دالة رئيسية غير متزامنة ---
async def main():
    # إعداد العميل للاتصال بشبكة TON التجريبية عبر Toncenter
    # !! تم إصلاح هذا الجزء ليتوافق مع إصدارات مختلفة من المكتبة !!
    config = {
        'trust_level': 2,
        'key': TONCENTER_API_KEY,
        'server': 'testnet.toncenter.com:443',
        '@type': 'liteServer'
    }
    client = LiteClient.from_config(config)

    print("Starting TON Wallet Monitor...")
    print(f"Monitoring address: {WALLET_ADDRESS}")
    print("-------------------------------------------------")

    try:
        await client.connect()
    except Exception as e:
        print(f"Failed to connect to TON network: {e}")
        return

    # الحصول على آخر معاملة معروفة للبدء منها
    try:
        account_state = await client.get_account_state(WALLET_ADDRESS)
        last_known_lt = account_state.last_tx_lt
        print(f"Last known transaction LT: {last_known_lt}. Waiting for new transactions...")
    except Exception as e:
        print(f"Could not get account state for {WALLET_ADDRESS}. Is the wallet activated? Error: {e}")
        print("Please make sure the address is correct and has at least one transaction.")
        await client.close()
        return

    # حلقة لا نهائية للتحقق من وجود معاملات جديدة
    while True:
        try:
            # الحصول على قائمة بالمعاملات الأخيرة
            transactions = await client.get_transactions(
                address=WALLET_ADDRESS,
                limit=10,
                lt_from=last_known_lt + 1
            )

            if transactions:
                for tx in transactions:
                    last_known_lt = tx.lt # تحديث آخر معاملة معروفة
                    
                    print("\n--- ✨ New Transaction Found! ✨ ---")
                    print(f"  Transaction LT: {tx.lt}")
                    print(f"  Hash: {tx.hash.hex()}")

                    in_msg = tx.in_msg
                    if in_msg and in_msg.is_internal:
                        sender_address = in_msg.info.src.to_str(is_user_friendly=True)
                        value_ton = in_msg.info.value_coins / 10**9
                        comment = in_msg.body.to_str() if in_msg.body else "No Comment"

                        print(f"  From: {sender_address}")
                        print(f"  Amount: {value_ton:.6f} TON")
                        print(f"  Comment/Memo: {comment}")
                        print("-------------------------------------")

            await asyncio.sleep(5) # الانتظار 5 ثوانٍ

        except Exception as e:
            print(f"An error occurred during monitoring: {e}")
            await asyncio.sleep(15) # الانتظار 15 ثانية عند حدوث خطأ

# --- تشغيل السكربت ---
if __name__ == "__main__":
    asyncio.run(main())

