# MyAgent ko 24x7 kaise chalaye — 3 raste

## Tumhara abhi ka plan (2026-12-11, tumne choose kiya)
- **Test ke liye: Render + UptimeRobot** — isi ko rakhte hain, aage ka baad me dekhenge
- **Final ke liye: apna PC** — jab PC aa jaye, tab PC pe chalana hai, Railway/Render band kar dena hai
- Dono pe ek saath mat chalana — bot double jawab dega

## Rasta 1 — Render + UptimeRobot (abhi testing ke liye)
Render free web service 15 minute bina traffic ke so jata hai. Tumhari websites isiliye nahi soti hain, kyunki UptimeRobot har 5 minute me unko ping karta hai. Wahi trick ab bot me bhi lagi hai.

- `run_24x7.py` me ek chota health server hai — `/health` pe `ok` deta hai (test kiya, `ok` aaya)
- UptimeRobot me naya monitor banao: HTTP(s), URL = tumhari Render service ka URL + `/health`, har 5 minute
- Isse Render ko inbound traffic milta rahega, to 15 minute wala sleep rule trigger nahi hoga

Saaf baat: ye trick **mostly** chalegi, 100% guarantee nahi hai. Render kabhi bhi free service restart kar sakta hai, aur restart pe files kho jati hain. Schedule ka time bilkul usi restart pe aa gaya to wo miss ho sakta hai. Testing ke liye ye theek hai, final ke liye nahi.

Render free ki spec (tumne pucha tha):
- RAM: 512 MB
- CPU: 0.5 CPU se kam
- Hours: 750 free instance hours per month (ek service mahine bhar chale to 744 hours lagte hain)
- Disk: persistent disk nahi milta, restart hote hi files kho jati hain
- Instance: sirf 1, no SSH, no scaling
- Tumhara bot halka hai — 100 MB se kam RAM use karta hai, isliye free wala kaafi hai

## Rasta 2 — Railway (pehle test ke liye socha tha, abhi nahi)
- 30 din ka $5 trial, uske baad $1/month credit
- Polling bot yaha jaagta rehta hai, kyunki wo khud Telegram se baat karta rehta hai
- Hamesha-on ke liye aage Hobby $5/month lag sakta hai
- Abhi Render choose kiya hai, isliye Railway band rakho

## Rasta 3 — Apna PC (final, personal use ke liye best, free)
Tumne sahi socha, personal use ke liye PC hi best hai. VPS lene ki zarurat nahi.

Windows PC pe:
1. Python 3.12 install karo, python.org se
2. Ye folder `my-agent` ko PC me copy karo
3. Command Prompt me:
```
cd my-agent
python run_24x7.py
```
4. PC on rahega, internet on rahega, tab tak bot chalega. PC band / sleep hote hi bot band ho jayega.
5. PC start hote hi auto chalane ke liye: ek shortcut banao, usko Startup folder me daalo.

Token aur API key ko `.env` file me rakho, kabhi code me mat likho:
```
TELEGRAM_BOT_TOKEN=<BotFather se mila token, chat me mat bhejna>
OPENAI_API_KEY=<baad me lagayenge, abhi mat daalo>
```

## Schedule miss ho gaya to kya hoga?
Agar PC band raha aur schedule ka time nikal gaya, to wo kaam us time nahi hoga.
Solution:
1. PC on hote hi agent pehle missed jobs ko chala dega — `run_24x7.py` start hote hi due jobs check karta hai. Lekin kaam late hoga, time pe nahi.
2. Important kaam ke liye Railway cron use karo — har 5 minute me ek baar check karega, PC band ho to bhi chalega
3. Final solution: chota VPS lo, wo 24x7 on rehta hai, PC band ho to bhi kaam hoga

## Minimum VPS configuration
Is bot ke liye bahut halka VPS kaafi hai:
- 1 vCPU
- 1 GB RAM (512 MB bhi chalega, 1 GB safe hai)
- 10-20 GB SSD disk
- Ubuntu 22.04
- GPU ki zarurat nahi hai, kyunki dimaag ka kaam API se hota hai, VPS pe nahi

Ye sabse chote $4-5/month wale VPS me aa jata hai.

Advance agent (browser + Drive/Instagram + scheduler) ke liye: 1 CPU, 1-2 GB RAM, 20 GB disk kaafi hai. Video / badi files ke saath: 2 CPU, 4 GB RAM, 50 GB disk. Muse ko 1.5 CPU aur 6 GB RAM milta hai, tumhare agent ko utna nahi chahiye hoga.

## Permanent free VPS — Oracle / Google
- Oracle Cloud Always Free: permanent hai, 2 OCPU + 12 GB RAM, 200 GB storage. Credit card verification chahiye, capacity milna mushkil hota hai, idle raha to reclaim ho sakta hai.
- Google Cloud e2-micro: 1 GB RAM, sirf US regions me, no end date. Bot ke liye kaafi hai, lekin RAM kam hai.
- Random "free VPS" wali sites se mat lena.
