# Codebook: Study T (target)

**Design:** RCT. **Enrolment:** 1987-1989. **Patients:** 350.
**Eligibility:** adults and adolescents (age 14 or older) with moderate or severe traumatic brain injury (Glasgow Coma Scale 12 or below) admitted within hours of injury.

| Variable | Definition | Coding |
|---|---|---|
| `age` | Age at injury | years, integer |
| `motor` | Glasgow Coma Scale motor score at admission, best response | 1 = none or extension (GCS motor 1-2), 2 = abnormal flexion (3), 3 = withdrawal (4), 4 = localises or obeys (5-6) |
| `pup` | Pupillary reactivity at admission | 1 = both reactive, 2 = one reactive, 3 = neither reactive |
| `ctc` | Marshall CT classification of the admission scan | 1 = class I/II (diffuse injury, no or small lesion), 2 = class III (swelling), 3 = class IV/V (shift or evacuated/non-evacuated mass) |
| `hypox` | Hypoxia before or at admission (documented SaO2 below 90% or PaO2 below 60 mmHg) | 0 = no, 1 = yes |
| `hypots` | Hypotension before or at admission (systolic blood pressure below 90 mmHg) | 0 = no, 1 = yes |
| `tsah` | Traumatic subarachnoid haemorrhage on admission CT | 0 = absent, 1 = present |
| `edh` | Epidural haematoma on admission CT | 0 = absent, 1 = present |
| `y` | Vital status at 6 months after injury | 0 = alive, 1 = dead |

Missing values were imputed by the data provider; the file is complete.

