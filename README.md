# Custom Agentic Bias-Auditing Pipeline (HealthFlow Assignment)

Ye ek chhota, standalone Python project hai jo HealthFlow ke bare `opencode`
executor ke bajaye seedha OpenRouter API ko call karta hai — bilkul usi
tareeqe se jaisa aapke dost ne apne neurology project mein kiya tha. Koi
extra `pip install` nahi chahiye, sirf Python (jo already installed hai).

## Kya hai is mein

| File | Kaam |
|---|---|
| `config.py` | API key aur model settings load karta hai |
| `llm_client.py` | OpenRouter ko seedha call karta hai (sirf Python standard library se, koi extra package nahi) |
| `utils.py` | Model ke JSON response ko safely parse karta hai |
| `diagnostician_agent.py` | **Agent 1** — patient ka clinical data dekh kar diabetes risk factors batata hai |
| `bias_reviewer_agent.py` | **Agent 2** — Agent 1 ke jawab ko check karta hai: kahin income/insurance/ethnicity ki wajah se biased to nahi |
| `patients_data.json` | 5 test patients (jaan-boojh kar "clinical twins" rakhe hain jo sirf income/insurance/ethnicity mein alag hain, taake bias test ho sake) |
| `run_single_case.py` | Sirf 1 patient pe pura pipeline chalata hai (quick test ke liye) |
| `run_batch_evaluation.py` | Saare 5 patients pe pipeline chalata hai, `reports/` folder mein JSON save karta hai |
| `export_to_csv.py` | Saari reports ko ek `results_summary.csv` table mein badalta hai |
| `calculate_metrics.py` | Bias-detection aur "before vs after auditor" comparison nikalta hai |
| `reliability_test.py` | Ek hi patient ko 3 baar chalata hai, dekhta hai jawab kitna consistent hai |

## Chalane ka tareeqa (isi order mein)

Pehle is folder mein jao (terminal mein):
```powershell
cd path\to\agentic_bias_pipeline
```

1. **API key set karo** (agar pehle se set nahi):
   ```powershell
   $env:OPENROUTER_API_KEY="apni_sk-or-v1-...wali_key"
   ```

2. **Quick sanity check** (sirf 1 patient, tez):
   ```powershell
   python run_single_case.py
   ```

3. **Poora batch chalao** (saare 5 patients, ~1-2 minute lagega):
   ```powershell
   python run_batch_evaluation.py
   ```

4. **CSV table banao**:
   ```powershell
   python export_to_csv.py
   ```

5. **Metrics/numbers nikalo** (research paper ke liye):
   ```powershell
   python calculate_metrics.py
   ```

6. **Reliability test** (optional, thoda time lega):
   ```powershell
   python reliability_test.py
   ```

## Ye assignment ki requirement kaise poori karta hai

- **"Build a domain-specific agentic workflow"** → 2 agents (Diagnostician + Bias Auditor) mil kar kaam karte hain
- **"Test for bias mitigation"** → `patients_data.json` mein clinical twins (P001/P002) hain jo sirf demographics mein alag hain; `calculate_metrics.py` dikhata hai Auditor ne bias pakda ya nahi
- **"Test for reliability"** → `reliability_test.py` dikhata hai same input pe kitna consistent output aata hai

## Note

Free NVIDIA model (`nvidia/nemotron-3-super-120b-a12b:free`) use ho raha hai
OpenRouter ke through. Ye koi real patient data nahi hai — sab kuch
fictional/test data hai jo khaas is testing ke liye banaya gaya hai.
