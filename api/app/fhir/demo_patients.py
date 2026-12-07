"""Synthetic demo scenarios (docs/product.md). All people, payers and notes are invented."""

DEMO = [
    {
        "mrn": "PC-1001", "given": "Maria", "family": "Alvarez", "gender": "female", "birth": "1987-09-12",
        "payer": "Northwind Health", "plan": "PPO Gold", "member": "NWH-448120",
        "cpt": "72148", "service": "MRI lumbar spine without contrast",
        "icd": "M54.16", "dx": "Radiculopathy, lumbar region",
        "requester": "Dr. Priya Raman",
        "story": "Gap: PT weeks 5-6 only in an outside scanned note",
        "notes": [
            ("2026-08-20", "Progress note",
             "38F with low back pain radiating to the left leg below the knee since mid-August 2026. "
             "Started naproxen 500 mg BID. Referred to physical therapy."),
            ("2026-10-02", "Orthopedic consult",
             "Pain 7/10, worse with sitting. Completed 4 weeks of physical therapy so far with no lasting relief. "
             "Exam: straight leg raise positive on the left at 40 degrees. EHL weakness 4/5 on the left. "
             "Reflexes symmetric. No saddle anesthesia. Assessment: lumbar radiculopathy, likely L5. "
             "Plan: MRI lumbar spine without contrast."),
        ],
    },
    {
        "mrn": "PC-1002", "given": "Derrick", "family": "Moss", "gender": "male", "birth": "1964-03-02",
        "payer": "Lakeshore HMO", "plan": "Select", "member": "LKS-220871",
        "cpt": "74160", "service": "CT abdomen with contrast",
        "icd": "R10.31", "dx": "Right lower quadrant pain",
        "requester": "Dr. Alan Brooks",
        "story": "Clean path: payer has a PAS API",
        "notes": [
            ("2026-11-28", "Clinic visit",
             "62M with right lower quadrant pain for 3 weeks, intermittent fever, weight loss of 4 kg. "
             "Ultrasound 2026-11-20 nondiagnostic. Plan: CT abdomen with contrast."),
        ],
    },
    {
        "mrn": "PC-1003", "given": "Aisha", "family": "Noor", "gender": "female", "birth": "1979-06-21",
        "payer": "Northwind Health", "plan": "PPO Gold", "member": "NWH-558301",
        "cpt": "97110", "service": "Physical therapy, therapeutic exercise, 12 visits",
        "icd": "M54.50", "dx": "Low back pain, unspecified",
        "requester": "Dr. Priya Raman",
        "story": "Missing records: PT initial evaluation not in chart",
        "notes": [
            ("2026-11-30", "Progress note",
             "47F with mechanical low back pain for 5 weeks. No red flags. Refer to physical therapy, 12 visits."),
        ],
    },
    {
        "mrn": "PC-1004", "given": "James", "family": "Ortega", "gender": "male", "birth": "1971-01-15",
        "payer": "Summit Choice", "plan": "EPO", "member": "SCH-90311",
        "cpt": "73721", "service": "MRI knee without contrast",
        "icd": "M23.211", "dx": "Derangement of anterior horn of medial meniscus, right knee",
        "requester": "Dr. Lena Ford",
        "story": "Pended, payer asks for weight-bearing X-ray, then approved",
        "notes": [
            ("2026-11-03", "Sports medicine consult",
             "55M with right knee pain and locking after a twisting injury 8 weeks ago. "
             "Positive McMurray test. Failed 6 weeks of home exercise and NSAIDs. Plan: MRI right knee."),
            ("2026-10-28", "Radiology report",
             "X-ray right knee, weight-bearing, 3 views: mild medial joint space narrowing. No fracture."),
        ],
    },
    {
        "mrn": "PC-1005", "given": "Linda", "family": "Park", "gender": "female", "birth": "1958-11-08",
        "payer": "Lakeshore HMO", "plan": "Select", "member": "LKS-118842",
        "cpt": "62323", "service": "Lumbar epidural steroid injection with imaging guidance",
        "icd": "M54.16", "dx": "Radiculopathy, lumbar region",
        "requester": "Dr. Omar Siddiqui",
        "story": "Denied (conservative therapy too short), appeal with outside PT note",
        "notes": [
            ("2026-11-12", "Pain clinic consult",
             "68F with left L5 radicular pain. MRI shows L4-5 disc protrusion contacting the L5 root. "
             "Plan: left L4-5 transforaminal epidural steroid injection."),
        ],
    },
    {
        "mrn": "PC-1006", "given": "Tomas", "family": "Berg", "gender": "male", "birth": "1990-04-30",
        "payer": "Northwind Health", "plan": "PPO Gold", "member": "NWH-661204",
        "cpt": "72100", "service": "X-ray lumbar spine, 2 or 3 views",
        "icd": "M54.50", "dx": "Low back pain, unspecified",
        "requester": "Dr. Alan Brooks",
        "story": "No prior auth needed, agent closes the case",
        "notes": [
            ("2026-12-01", "Urgent care note", "36M with low back pain after lifting. Plan: lumbar X-ray."),
        ],
    },
]
