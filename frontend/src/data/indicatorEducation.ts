export interface IndicatorEducationEntry {
  latexEn: string;
  latexFr: string;
  whatItMeasures: { en: string; fr: string };
  causes: { en: string[]; fr: string[] };
  levers: { en: string[]; fr: string[] };
  whenToDiscuss: { en: string; fr: string };
}

export const INDICATOR_EDUCATION: Record<string, IndicatorEducationEntry> = {
  bmi: {
    latexEn: String.raw`\text{BMI} = \frac{\text{Weight}_{\text{kg}}}{\left(\text{Height}_{\text{m}}\right)^{2}}`,
    latexFr: String.raw`\text{IMC} = \frac{\text{Poids}_{\text{kg}}}{\left(\text{Taille}_{\text{m}}\right)^{2}}`,
    whatItMeasures: {
      en: 'Simple ratio of total body mass to squared height. Useful as a population screening index, but blind to whether mass comes from fat or muscle and where fat is stored.',
      fr: "Rapport simple entre le poids total et le carré de la taille. Utile comme repère statistique global, mais incapable de distinguer la masse grasse de la masse musculaire ni la répartition abdominale.",
    },
    causes: {
      en: [
        'Sustained positive energy balance (energy intake exceeding expenditure) increasing fat stores',
        'High skeletal muscle mass (can raise BMI into 25–29.9 without excess adiposity)',
        'Fluid retention, medications (corticosteroids, some psychotropics), or endocrine conditions',
        'Very low BMI (< 18.5): energy deficit, malabsorption, chronic illness, or loss of muscle mass',
      ],
      fr: [
        'Bilan énergétique durablement excédentaire favorisant le stockage adipeux',
        'Masse musculaire élevée (peut placer l’IMC en « surpoids » sans excès de graisse)',
        'Rétention hydrique, certains traitements (corticoïdes, psychotropes) ou facteurs endocriniens',
        'IMC très bas (< 18,5) : déficit énergétique, malabsorption ou perte de masse musculaire',
      ],
    },
    levers: {
      en: [
        'Always interpret alongside waist-to-height ratio (WHtR), fat mass index (FMI), and fat-free mass index (FFMI)',
        'If excess fat mass is confirmed, aim for gradual fat loss while preserving lean mass via resistance training and adequate protein intake',
        'If BMI is low with low FFMI, focus on progressive resistance exercise and sufficient caloric/protein intake',
      ],
      fr: [
        'Toujours croiser avec le rapport tour de taille / taille (WHtR), l’indice de masse grasse (FMI) et l’indice de masse non grasse (FFMI)',
        'En cas d’excès réel de masse grasse : réduction progressive de l’adiposité en préservant le muscle (renforcement musculaire + apports protéiques suffisants)',
        'En cas d’IMC bas avec masse maigre faible : renforcement musculaire progressif et apports énergétiques/protéiques adaptés',
      ],
    },
    whenToDiscuss: {
      en: 'Worth discussing with a clinician when BMI ≥ 30 (or < 18.5), or in case of rapid unintentional weight change (> 5% in 3–6 months).',
      fr: "Pertinent à évoquer avec un médecin si IMC ≥ 30 (ou < 18,5), ou en cas de variation de poids rapide et involontaire (> 5 % en 3 à 6 mois).",
    },
  },

  whtr: {
    latexEn: String.raw`\text{WHtR} = \frac{\text{Waist}_{\text{cm}}}{\text{Height}_{\text{cm}}}`,
    latexFr: String.raw`\text{WHtR} = \frac{\text{Tour de taille}_{\text{cm}}}{\text{Taille}_{\text{cm}}}`,
    whatItMeasures: {
      en: 'Direct anthropometric proxy of central (abdominal/visceral) adiposity normalized for stature. Across populations, keeping waist circumference below half your height (< 0.50) strongly correlates with lower cardiometabolic risk.',
      fr: "Indicateur anthropométrique direct de l’adiposité abdominale (viscérale) ramenée à la taille. Garder un tour de taille inférieur à la moitié de sa taille (< 0,50) est fortement associé à un risque cardiométabolique réduit.",
    },
    causes: {
      en: [
        'Accumulation of visceral adipose tissue around abdominal organs',
        'Excess refined carbohydrates, added sugars, alcohol, and prolonged sedentariness',
        'Chronic stress / elevated cortisol and insufficient sleep promoting central fat storage',
        'Measurement inconsistency (measuring over clothing, after meals, or at a different anatomical level)',
      ],
      fr: [
        'Accumulation de graisse viscérale intra-abdominale autour des organes',
        'Excès de sucres libres, glucides raffinés, alcool et sédentarité prolongée',
        'Stress chronique (cortisol) et manque de sommeil favorisant le stockage abdominal',
        'Erreur de mesure (ruban mal positionné, ventre contracté/gonflé ou mesure après repas)',
      ],
    },
    levers: {
      en: [
        'Regular aerobic activity (brisk walking, cycling, running) + resistance training preferentially mobilize visceral fat',
        'Reducing alcohol, sugary beverages, and ultra-processed energy-dense foods',
        'Standardize measurements: morning, fasted, end of normal exhalation, midpoint between lowest rib and iliac crest',
      ],
      fr: [
        'Activité d’endurance régulière (marche rapide, vélo, course) + musculation : la graisse viscérale est la première à répondre à l’exercice',
        'Réduction de l’alcool, des boissons sucrées et des aliments ultra-transformés très denses en calories',
        'Standardiser la prise de mesure : le matin à jeun, en fin d’expiration normale, à mi-distance entre la dernière côte et la crête iliaque',
      ],
    },
    whenToDiscuss: {
      en: 'If WHtR ≥ 0.50–0.60, pairing it with fasting lipids, fasting glucose/HbA1c, and blood pressure clarifies actual cardiometabolic impact.',
      fr: "Au-delà de 0,50–0,60, associer cette mesure à un bilan métabolique (glycémie/HbA1c, bilan lipidique, tension artérielle) permet d’évaluer l’impact réel.",
    },
  },

  whr: {
    latexEn: String.raw`\text{WHR} = \frac{\text{Waist}_{\text{cm}}}{\text{Hip}_{\text{cm}}}`,
    latexFr: String.raw`\text{WHR} = \frac{\text{Tour de taille}_{\text{cm}}}{\text{Tour de hanches}_{\text{cm}}}`,
    whatItMeasures: {
      en: 'Reflects body fat distribution between abdominal (android) and gluteofemoral (gynoid) depots. Higher ratios indicate proportionally greater central adiposity or lower gluteofemoral muscle/fat.',
      fr: "Reflète la répartition entre la graisse abdominale (androïde) et la région hanches/fessiers (gynoïde). Un ratio élevé traduit une adiposité plus centrale ou une masse musculaire glutéale faible.",
    },
    causes: {
      en: [
        'Visceral abdominal fat accumulation relative to hip circumference',
        'Low gluteal and lower-body skeletal muscle mass',
        'Age-related hormonal shifts (e.g., menopause or declining testosterone) redistributing fat centrally',
      ],
      fr: [
        'Accumulation de graisse abdominale par rapport au tour de hanches',
        'Faible masse musculaire des fessiers et des membres inférieurs',
        'Évolutions hormonales liées à l’âge redistribuant le tissu adipeux vers l’abdomen',
      ],
    },
    levers: {
      en: [
        'Combine aerobic exercise (to reduce abdominal fat) with lower-body strength training (squats, hip hinges, lunges)',
        'Limit excess alcohol and refined sugars that drive abdominal fat storage',
        'Track waist and hip circumferences separately as well, since equal loss in both keeps the ratio unchanged',
      ],
      fr: [
        'Associer endurance (réduction du tour de taille) et renforcement du bas du corps (maintien/gain musculaire des hanches et cuisses)',
        'Limiter l’alcool et les sucres raffinés qui favorisent le stockage abdominal',
        'Suivre aussi le tour de taille isolément, car une perte simultanée à la taille et aux hanches peut laisser le ratio inchangé',
      ],
    },
    whenToDiscuss: {
      en: 'Useful context alongside WHtR and blood markers when evaluating central adiposity risk (WHO thresholds: ≥ 0.90 men, ≥ 0.85 women).',
      fr: "Utile en complément du WHtR et des bilans sanguins (seuils OMS : ≥ 0,90 chez l’homme, ≥ 0,85 chez la femme).",
    },
  },

  absi: {
    latexEn: String.raw`\text{ABSI} = \frac{\text{Waist}_{\text{m}}}{\text{BMI}^{2/3}\,\cdot\,\text{Height}_{\text{m}}^{1/2}}`,
    latexFr: String.raw`\text{ABSI} = \frac{\text{Tour de taille}_{\text{m}}}{\text{IMC}^{2/3}\,\cdot\,\text{Taille}_{\text{m}}^{1/2}}`,
    whatItMeasures: {
      en: 'Research body-shape index capturing waist circumference excess relative to what is expected for a given height and BMI — statistically independent of BMI itself.',
      fr: "Indice de forme corporelle issu de la recherche mesurant l’excès de tour de taille par rapport à ce qui serait attendu pour un IMC et une taille donnés.",
    },
    causes: {
      en: [
        'High abdominal circumference combined with relatively low peripheral lean/muscle mass',
        'Sarcopenic abdominal adiposity (central fat gain with limb muscle loss)',
      ],
      fr: [
        'Tour de taille élevé associé à une masse musculaire périphérique relativement faible',
        'Profil d’adiposité abdominale avec perte musculaire (sarcopénie)',
      ],
    },
    levers: {
      en: [
        'Reduce waist circumference while preserving or building skeletal muscle mass through resistance training',
        'Monitor longitudinal trend alongside WHtR and FFMI rather than isolating a single ABSI number',
      ],
      fr: [
        'Réduire le tour de taille tout en construisant ou préservant la masse musculaire par un entraînement en résistance',
        'Suivre son évolution dans le temps avec le WHtR et le FFMI plutôt qu’une valeur isolée',
      ],
    },
    whenToDiscuss: {
      en: 'Research metric without universal clinical cut-offs; interpret via age/sex percentiles and established clinical indicators.',
      fr: "Indicateur de recherche sans seuil clinique universel ; à interpréter avec des marqueurs cliniques validés.",
    },
  },

  bri: {
    latexEn: String.raw`\text{BRI} = 364.2 - 365.5\,\sqrt{1 - \left(\frac{\text{Waist}_{\text{m}}}{\pi\,\cdot\,\text{Height}_{\text{m}}}\right)^{2}}`,
    latexFr: String.raw`\text{BRI} = 364{,}2 - 365{,}5\,\sqrt{1 - \left(\frac{\text{Tour de taille}_{\text{m}}}{\pi\,\cdot\,\text{Taille}_{\text{m}}}\right)^{2}}`,
    whatItMeasures: {
      en: 'Geometric Body Roundness Index modeling the torso as an ellipse from waist and height to estimate visceral adiposity and body fat percentage.',
      fr: "Indice géométrique de rondeur corporelle modélisant le tronc comme une ellipse à partir du tour de taille et de la taille pour estimer l’adiposité viscérale.",
    },
    causes: {
      en: [
        'Increased central waist circumference relative to height (visceral fat expansion)',
        'Very low BRI (< 3.4) in population studies can sometimes reflect underweight, frailty, or low muscle reserve',
      ],
      fr: [
        'Augmentation du tour de taille par rapport à la taille (expansion de la graisse viscérale)',
        'Un BRI très bas (< 3,4) dans les études populationnelles peut parfois refléter une maigreur ou une faible réserve musculaire',
      ],
    },
    levers: {
      en: [
        'Same drivers as WHtR: visceral fat reduction through aerobic + resistance training, whole-food dietary quality, sleep regularity, and limiting alcohol/free sugars',
      ],
      fr: [
        'Mêmes leviers que le WHtR : réduction de la graisse viscérale via endurance + musculation, alimentation peu transformée, sommeil régulier et limitation de l’alcool et des sucres libres',
      ],
    },
    whenToDiscuss: {
      en: 'Emerging epidemiological marker (NHANES 2024); values ≥ 5.5–6.9 warrant checking blood pressure, fasting glucose/HbA1c, and lipids.',
      fr: "Marqueur épidémiologique récent (NHANES 2024) ; des valeurs ≥ 5,5–6,9 invitent à vérifier tension, glycémie/HbA1c et bilan lipidique.",
    },
  },

  bai: {
    latexEn: String.raw`\text{BAI} = \frac{\text{Hip}_{\text{cm}}}{\left(\text{Height}_{\text{m}}\right)^{1.5}} - 18`,
    latexFr: String.raw`\text{BAI} = \frac{\text{Tour de hanches}_{\text{cm}}}{\left(\text{Taille}_{\text{m}}\right)^{1{,}5}} - 18`,
    whatItMeasures: {
      en: 'Weight-free estimate of body fat percentage based solely on hip circumference and height.',
      fr: "Estimation du pourcentage de masse grasse sans balance, basée uniquement sur le tour de hanches et la taille.",
    },
    causes: {
      en: [
        'Subcutaneous hip/gluteal fat volume as well as pelvic bone structure and gluteal musculature',
        'Can overestimate fatness in muscular individuals with developed lower bodies or shorter stature',
      ],
      fr: [
        'Volume adipeux sous-cutané des hanches, mais aussi morphologie du bassin et masse musculaire fessière',
        'Peut surestimer la masse grasse chez les sportifs ayant un bas du corps musclé',
      ],
    },
    levers: {
      en: [
        'Prefer direct body composition assessments (DXA or standardized BIA) and waist-based indices (WHtR, RFM) over BAI when available',
      ],
      fr: [
        'Privilégier une mesure directe de composition corporelle (DXA ou impédancemétrie standardisée) et les indices basés sur la taille (WHtR, RFM)',
      ],
    },
    whenToDiscuss: {
      en: 'Secondary research estimate only; never used alone for clinical decisions.',
      fr: "Estimation secondaire de recherche uniquement ; ne sert jamais seul à une décision clinique.",
    },
  },

  rfm: {
    latexEn: String.raw`\text{RFM}_{\text{M}} = 64 - 20\,\frac{\text{Height}}{\text{Waist}} \qquad \text{RFM}_{\text{F}} = 76 - 20\,\frac{\text{Height}}{\text{Waist}}`,
    latexFr: String.raw`\text{RFM}_{\text{H}} = 64 - 20\,\frac{\text{Taille}}{\text{Tour de taille}} \qquad \text{RFM}_{\text{F}} = 76 - 20\,\frac{\text{Taille}}{\text{Tour de taille}}`,
    whatItMeasures: {
      en: 'Relative Fat Mass estimates whole-body fat percentage from height, waist circumference, and biological sex — generally outperforming BMI for predicting DXA-measured body fat.',
      fr: "La Masse Grasse Relative estime le pourcentage de graisse corporelle à partir de la taille, du tour de taille et du sexe biologique — généralement bien plus fiable que l’IMC face à la DXA.",
    },
    causes: {
      en: [
        'Direct mathematical reflection of waist-to-height proportion',
        'Excess total and abdominal fat mass driven by caloric surplus, sedentariness, or metabolic factors',
      ],
      fr: [
        'Reflet direct du rapport entre tour de taille et taille',
        'Excès de masse grasse totale et abdominale lié au bilan énergétique, à la sédentarité ou à des facteurs métaboliques',
      ],
    },
    levers: {
      en: [
        'Reducing waist circumference via sustainable nutrition, regular aerobic exercise, and strength training directly lowers RFM',
        'Cross-check with BIA/DXA body fat % to track muscle vs. fat changes accurately',
      ],
      fr: [
        'La réduction du tour de taille via une alimentation équilibrée, l’endurance et le renforcement musculaire diminue directement le RFM',
        'Croiser avec la composition corporelle (BIA/DXA) pour confirmer la préservation de la masse maigre',
      ],
    },
    whenToDiscuss: {
      en: 'High RFM (≥ 30% men, ≥ 40% women) correlates with higher cardiometabolic risk and justifies reviewing metabolic labs.',
      fr: "Un RFM élevé (≥ 30 % homme, ≥ 40 % femme) est corrélé au risque cardiométabolique et justifie un suivi biologique régulier.",
    },
  },

  conicity_index: {
    latexEn: String.raw`\text{CI} = \frac{\text{Waist}_{\text{m}}}{0.109\,\sqrt{\dfrac{\text{Weight}_{\text{kg}}}{\text{Height}_{\text{m}}}}}`,
    latexFr: String.raw`\text{IC} = \frac{\text{Tour de taille}_{\text{m}}}{0{,}109\,\sqrt{\dfrac{\text{Poids}_{\text{kg}}}{\text{Taille}_{\text{m}}}}}`,
    whatItMeasures: {
      en: 'Geometric index comparing waist circumference to a cylinder of the same weight and height (ranges roughly 1.00 = cylinder to 1.73 = double cone).',
      fr: "Indice géométrique comparant le tour de taille à un cylindre de même poids et de même taille (environ 1,00 = cylindre à 1,73 = double cône).",
    },
    causes: {
      en: ['Concentration of body volume around the abdomen rather than evenly along the body'],
      fr: ['Concentration du volume corporel autour de l’abdomen plutôt que réparti sur l’ensemble du corps'],
    },
    levers: {
      en: ['Focus on waist reduction and whole-body muscle preservation; track trends over time'],
      fr: ['Réduction progressive du tour de taille et maintien de la masse musculaire globale ; suivi longitudinal'],
    },
    whenToDiscuss: {
      en: 'Epidemiological research parameter; interpret alongside WHtR and metabolic markers.',
      fr: "Paramètre de recherche épidémiologique ; à lire en complément du WHtR et des bilans métaboliques.",
    },
  },

  avi: {
    latexEn: String.raw`\text{AVI} = \frac{2\,\left(\text{Waist}_{\text{cm}}\right)^{2} + 0.7\,\left(\text{Waist}_{\text{cm}} - \text{Hip}_{\text{cm}}\right)^{2}}{1000}`,
    latexFr: String.raw`\text{AVI} = \frac{2\,\left(\text{Tour de taille}_{\text{cm}}\right)^{2} + 0{,}7\,\left(\text{Tour de taille}_{\text{cm}} - \text{Tour de hanches}_{\text{cm}}\right)^{2}}{1000}`,
    whatItMeasures: {
      en: 'Estimates total abdominal volume (in liters) geometrically from waist and hip circumferences; associated with insulin resistance in research cohorts.',
      fr: "Estime géométriquement le volume abdominal total (en litres) à partir des tours de taille et de hanches ; associé à l’insulinorésistance dans plusieurs cohortes.",
    },
    causes: {
      en: ['Abdominal fat expansion (visceral + subcutaneous abdominal depots)'],
      fr: ['Augmentation du volume adipeux abdominal (graisse viscérale et sous-cutanée)'],
    },
    levers: {
      en: ['Aerobic activity, resistance training, dietary fiber, reduced free sugars and alcohol'],
      fr: ['Endurance, renforcement musculaire, fibres alimentaires, réduction des sucres libres et de l’alcool'],
    },
    whenToDiscuss: {
      en: 'Research estimator without fixed clinical cut-offs; pair with TyG, HOMA-IR, or HbA1c if abdominal volume is rising.',
      fr: "Estimateur de recherche sans seuil clinique fixe ; à croiser avec TyG, HOMA-IR ou HbA1c si le volume abdominal augmente.",
    },
  },

  wwi: {
    latexEn: String.raw`\text{WWI} = \frac{\text{Waist}_{\text{cm}}}{\sqrt{\text{Weight}_{\text{kg}}}}`,
    latexFr: String.raw`\text{WWI} = \frac{\text{Tour de taille}_{\text{cm}}}{\sqrt{\text{Poids}_{\text{kg}}}}`,
    whatItMeasures: {
      en: 'Weight-Adjusted Waist Index standardizes waist circumference by total body weight, positively correlating with fat mass and negatively with muscle mass.',
      fr: "Indice du tour de taille ajusté au poids, positivement corrélé à la masse grasse et négativement corrélé à la masse musculaire.",
    },
    causes: {
      en: ['High abdominal fat paired with low skeletal muscle mass (increases strongly with aging and sedentariness)'],
      fr: ['Graisse abdominale élevée combinée à une masse musculaire faible (augmente avec la sédentarité et l’âge)'],
    },
    levers: {
      en: ['Dual goal: shrink waist circumference while building/maintaining lean muscle via progressive resistance exercise and adequate protein'],
      fr: ['Double objectif : diminuer le tour de taille tout en développant ou préservant le muscle (musculation progressive + protéines suffisantes)'],
    },
    whenToDiscuss: {
      en: 'Emerging research index; useful longitudinally with FFMI and SMI to detect hidden muscle loss.',
      fr: "Indice émergent de recherche ; pertinent en suivi longitudinal avec le FFMI et le SMI.",
    },
  },

  fmi: {
    latexEn: String.raw`\text{FMI} = \frac{\text{Fat Mass}_{\text{kg}}}{\left(\text{Height}_{\text{m}}\right)^{2}}`,
    latexFr: String.raw`\text{FMI} = \frac{\text{Masse grasse}_{\text{kg}}}{\left(\text{Taille}_{\text{m}}\right)^{2}}`,
    whatItMeasures: {
      en: 'Fat Mass Index normalizes absolute fat mass by height squared — separating true adiposity from muscle mass (unlike BMI).',
      fr: "L’indice de masse grasse normalise la masse grasse absolue par le carré de la taille — isolant la véritable adiposité indépendamment du muscle (contrairement à l’IMC).",
    },
    causes: {
      en: [
        'Excess fat storage relative to stature',
        'BIA hydration shifts can artificially swing estimated fat mass by ±1–2 kg day-to-day',
      ],
      fr: [
        'Excès de tissu adipeux rapporté à la stature',
        'Variations d’hydratation sur balance impédancemètre (BIA) pouvant faire fluctuer la mesure de ±1 à 2 kg',
      ],
    },
    levers: {
      en: [
        'Moderate, sustainable caloric deficit paired with resistance training and adequate protein (1.4–2.0 g/kg target lean weight) to reduce FMI while keeping FFMI stable',
        'Weigh under consistent conditions (morning, fasted, after voiding) to reduce BIA noise',
      ],
      fr: [
        'Déficit énergétique modéré et durable associé à la musculation et à un apport protéique suffisant pour faire baisser le FMI sans perdre de masse maigre (FFMI)',
        'Standardiser les mesures BIA (matin, à jeun, vessie vide) pour limiter le bruit lié à l’hydratation',
      ],
    },
    whenToDiscuss: {
      en: 'High FMI (≥ 9 kg/m² men, ≥ 13 kg/m² women) or very low FMI (< 3 men, < 5 women) warrants clinical context.',
      fr: "Un FMI élevé (≥ 9 kg/m² homme, ≥ 13 kg/m² femme) ou très bas (< 3 homme, < 5 femme) mérite une mise en perspective globale.",
    },
  },

  ffmi: {
    latexEn: String.raw`\text{FFMI} = \frac{\text{Fat-Free Mass}_{\text{kg}}}{\left(\text{Height}_{\text{m}}\right)^{2}}`,
    latexFr: String.raw`\text{FFMI} = \frac{\text{Masse non grasse}_{\text{kg}}}{\left(\text{Taille}_{\text{m}}\right)^{2}}`,
    whatItMeasures: {
      en: 'Fat-Free Mass Index quantifies lean tissue (muscle, bone, organs, water) relative to height squared. Low FFMI is a core GLIM criterion for muscle depletion / malnutrition.',
      fr: "Quantifie la masse non grasse (muscles, os, organes, eau) ramenée à la taille au carré. Un FFMI bas est un critère GLIM reconnu de déplétion musculaire.",
    },
    causes: {
      en: [
        'Insufficient resistance stimulus (sedentariness, prolonged bed rest)',
        'Inadequate protein intake or overly aggressive weight-loss diets causing muscle catabolism',
        'Age-related anabolic resistance or chronic inflammatory conditions',
      ],
      fr: [
        'Manque de stimulation mécanique / musculaire (sédentarité, immobilisation)',
        'Apport protéique insuffisant ou restriction calorique trop agressive entraînant une fonte musculaire',
        'Résistance anabolique liée à l’âge ou inflammation chronique',
      ],
    },
    levers: {
      en: [
        'Progressive resistance training 2–4×/week targeting major muscle groups',
        'Evenly distributed daily protein intake (~1.2–1.8 g/kg/day depending on age and activity)',
        'Avoid crash diets; monitor FFMI trend during any weight reduction',
      ],
      fr: [
        'Renforcement musculaire progressif 2 à 4 fois/semaine sollicitant les grands groupes musculaires',
        'Apports protéiques suffisants et bien répartis sur la journée (~1,2 à 1,8 g/kg/j selon l’âge et l’activité)',
        'Éviter les régimes trop restrictifs et surveiller que le FFMI reste stable lors d’une perte de poids',
      ],
    },
    whenToDiscuss: {
      en: 'FFMI < 17 kg/m² (men) or < 15 kg/m² (women), or rapid FFMI decline, should be discussed with a physician or clinical dietitian.',
      fr: "Un FFMI < 17 kg/m² (homme) ou < 15 kg/m² (femme), ou une baisse rapide, mérite un avis médical ou diététique.",
    },
  },

  smi_height: {
    latexEn: String.raw`\text{SMI}_{h^{2}} = \frac{\text{Skeletal Muscle Mass}_{\text{kg}}}{\left(\text{Height}_{\text{m}}\right)^{2}}`,
    latexFr: String.raw`\text{SMI}_{h^{2}} = \frac{\text{Masse musculaire squelettique}_{\text{kg}}}{\left(\text{Taille}_{\text{m}}\right)^{2}}`,
    whatItMeasures: {
      en: 'Height-normalized Skeletal Muscle Index (Janssen criteria) measuring absolute skeletal muscle reserve, closely tied to metabolic capacity and physical resilience.',
      fr: "Indice de masse musculaire squelettique normalisé par la taille au carré (critères de Janssen), reflet direct de la réserve musculaire et métabolique.",
    },
    causes: {
      en: ['Low resistance activity, aging (sarcopenia), insufficient dietary protein, or prolonged caloric deficit'],
      fr: ['Faible activité de renforcement, vieillissement (sarcopénie), apports protéiques insuffisants ou déficit calorique prolongé'],
    },
    levers: {
      en: ['Progressive strength training, sufficient protein + leucine-rich meals, adequate sleep and vitamin D status'],
      fr: ['Entraînement en force progressif, apports protéiques adaptés, sommeil récupérateur et statut suffisant en vitamine D'],
    },
    whenToDiscuss: {
      en: 'Values below < 8.51 (men) or < 5.76 kg/m² (women) suggest low muscle reserve and benefit from DXA verification or medical evaluation.',
      fr: "Des valeurs < 8,51 (homme) ou < 5,76 kg/m² (femme) évoquent une faible réserve musculaire ; une confirmation DXA ou un avis médical est utile.",
    },
  },

  smi_pct: {
    latexEn: String.raw`\text{SMI}_{\%} = \frac{\text{Skeletal Muscle Mass}_{\text{kg}}}{\text{Weight}_{\text{kg}}} \times 100`,
    latexFr: String.raw`\text{SMI}_{\%} = \frac{\text{Masse musculaire squelettique}_{\text{kg}}}{\text{Poids}_{\text{kg}}} \times 100`,
    whatItMeasures: {
      en: 'Percentage of total body weight composed of skeletal muscle. Sensitive both to low muscle mass and to excess fat mass diluting the ratio.',
      fr: "Part de la masse musculaire squelettique dans le poids total. Sensible à la fois au manque de muscle et à l’excès de masse grasse qui dilue ce pourcentage.",
    },
    causes: {
      en: ['High fat mass (lowers percentage even if absolute muscle is normal) or true loss of skeletal muscle'],
      fr: ['Masse grasse élevée (fait baisser le pourcentage même si le muscle absolu est correct) ou perte réelle de muscle'],
    },
    levers: {
      en: ['Check alongside absolute SMI (kg/m²) to see whether the priority is losing excess fat, building muscle, or both'],
      fr: ['Croiser avec le SMI absolu (kg/m²) pour savoir si la priorité est de réduire la masse grasse, de gagner du muscle, ou les deux'],
    },
    whenToDiscuss: {
      en: 'Useful functional indicator alongside grip strength and absolute muscle mass (SMI / ALMI).',
      fr: "Indicateur fonctionnel complémentaire à la force musculaire et à la masse musculaire absolue (SMI / ALMI).",
    },
  },

  almi: {
    latexEn: String.raw`\text{ALMI} = \frac{\text{Appendicular Lean Mass}_{\text{kg}}}{\left(\text{Height}_{\text{m}}\right)^{2}}`,
    latexFr: String.raw`\text{ALMI} = \frac{\text{Masse maigre appendiculaire}_{\text{kg}}}{\left(\text{Taille}_{\text{m}}\right)^{2}}`,
    whatItMeasures: {
      en: 'Appendicular Lean Mass Index (arms + legs lean mass / height²), the EWGSOP2 reference metric for diagnosing low muscle quantity in sarcopenia.',
      fr: "Indice de masse maigre appendiculaire (bras + jambes / taille²), référence européenne EWGSOP2 pour évaluer la quantité musculaire.",
    },
    causes: {
      en: ['Limb muscle deconditioning, prolonged inactivity, low protein intake, aging, or chronic catabolic illness'],
      fr: ['Déconditionnement musculaire des membres, inactivité, apports protéiques faibles, âge ou maladie catabolique'],
    },
    levers: {
      en: ['Compound upper- and lower-body resistance training + optimal daily protein intake'],
      fr: ['Renforcement musculaire polyarticulaire (haut et bas du corps) + apports protéiques optimaux'],
    },
    whenToDiscuss: {
      en: 'EWGSOP2 low-quantity cut-offs (< 7.0 kg/m² men, < 5.5 kg/m² women) are best confirmed with DXA and strength testing.',
      fr: "Les seuils EWGSOP2 (< 7,0 kg/m² homme, < 5,5 kg/m² femme) gagnent à être confirmés par DXA et évaluation de la force.",
    },
  },

  lap: {
    latexEn: String.raw`\text{LAP}_{\text{M}} = (\text{Waist}_{\text{cm}} - 65)\times \text{TG}_{\text{mmol/L}} \qquad \text{LAP}_{\text{F}} = (\text{Waist}_{\text{cm}} - 58)\times \text{TG}_{\text{mmol/L}}`,
    latexFr: String.raw`\text{LAP}_{\text{H}} = (\text{Tour de taille}_{\text{cm}} - 65)\times \text{TG}_{\text{mmol/L}} \qquad \text{LAP}_{\text{F}} = (\text{Tour de taille}_{\text{cm}} - 58)\times \text{TG}_{\text{mmol/L}}`,
    whatItMeasures: {
      en: 'Lipid Accumulation Product combines abdominal waist excess with fasting triglycerides to quantify lipid over-accumulation in ectopic/visceral compartments.',
      fr: "Le produit d’accumulation lipidique combine l’excès de tour de taille et les triglycérides à jeun pour refléter la surcharge lipidique viscérale et ectopique.",
    },
    causes: {
      en: [
        'Simultaneous abdominal adiposity and elevated fasting triglycerides',
        'High intake of refined sugars, fructose, alcohol, and excess calories stimulating hepatic triglyceride output',
        'Non-fasting blood draw artificially inflating triglycerides',
      ],
      fr: [
        'Association d’une adiposité abdominale et de triglycérides élevés',
        'Apport élevé en sucres rapides, fructose, alcool et excès calorique stimulant la production hépatique de triglycérides',
        'Prise de sang effectuée sans jeûne strict (10–12 h) faussant les triglycérides à la hausse',
      ],
    },
    levers: {
      en: [
        'Cut back on free sugars, sugary drinks, refined starches, and alcohol (triglycerides often drop substantially within weeks)',
        'Regular aerobic exercise + marine omega-3 fatty acids (fatty fish) and visceral fat reduction',
      ],
      fr: [
        'Réduire fortement sucres libres, boissons sucrées, féculents raffinés et alcool (les triglycérides répondent souvent très vite en quelques semaines)',
        'Activité d’endurance régulière, oméga-3 marins (poissons gras) et réduction du tour de taille',
      ],
    },
    whenToDiscuss: {
      en: 'Research marker without universal clinical cut-offs; check hepatic enzymes (ALAT/GGT) and fasting glycemia/HbA1c if both waist and triglycerides are elevated.',
      fr: "Marqueur de recherche sans seuil universel ; si taille et triglycérides sont élevés ensemble, surveiller aussi ALAT/GGT et glycémie/HbA1c.",
    },
  },

  vai: {
    latexEn: String.raw`\text{VAI}_{\text{M}} = \left(\frac{\text{WC}}{39.68 + 1.88\,\text{BMI}}\right)\!\left(\frac{\text{TG}}{1.03}\right)\!\left(\frac{1.31}{\text{HDL}}\right)`,
    latexFr: String.raw`\text{VAI}_{\text{H}} = \left(\frac{\text{TT}}{39{,}68 + 1{,}88\,\text{IMC}}\right)\!\left(\frac{\text{TG}}{1{,}03}\right)\!\left(\frac{1{,}31}{\text{HDL}}\right)`,
    whatItMeasures: {
      en: 'Visceral Adiposity Index integrates waist, BMI, fasting triglycerides, and HDL-C to reflect visceral fat dysfunction and cardiometabolic insulin resistance.',
      fr: "L’indice d’adiposité viscérale combine tour de taille, IMC, triglycérides à jeun et HDL-c pour évaluer la dysfonction du tissu adipeux viscéral et l’insulinorésistance.",
    },
    causes: {
      en: [
        'Visceral fat accumulation paired with atherogenic dyslipidemia (high triglycerides + low HDL-C)',
        'Refined carbohydrate / sugar / alcohol excess, sedentariness, smoking (lowers HDL-C), and insulin resistance',
      ],
      fr: [
        'Graisse viscérale associée à une dyslipidémie athérogène (triglycérides élevés + HDL bas)',
        'Excès de sucres raffinés ou d’alcool, sédentarité, tabagisme (qui abaisse le HDL) et résistance à l’insuline',
      ],
    },
    levers: {
      en: [
        'Aerobic + resistance exercise (simultaneously lowers TG, raises HDL-C, and reduces visceral fat)',
        'Limit added sugars, refined carbohydrates, and alcohol; prioritize unsaturated fats (olive oil, nuts, fatty fish) and soluble fiber',
        'Smoking cessation if applicable (significantly improves HDL-C)',
      ],
      fr: [
        'Endurance + musculation (baisse les TG, augmente le HDL-c et diminue la graisse viscérale simultanément)',
        'Limiter sucres ajoutés, glucides raffinés et alcool ; privilégier acides gras insaturés (huile d’olive, noix, poissons gras) et fibres solubles',
        'Arrêt du tabac le cas échéant (améliore nettement le HDL-c)',
      ],
    },
    whenToDiscuss: {
      en: 'Persistent VAI ≥ 2.52 suggests investigating full cardiometabolic risk (blood pressure, HbA1c, ApoB, liver panel).',
      fr: "Un VAI durablement ≥ 2,52 justifie de vérifier l’ensemble du profil cardiométabolique (tension, HbA1c, ApoB, bilan hépatique).",
    },
  },

  homa_ir: {
    latexEn: String.raw`\text{HOMA-IR} = \frac{\text{Glucose}_{\text{mmol/L}} \times \text{Insulin}_{\mu\text{IU/mL}}}{22.5}`,
    latexFr: String.raw`\text{HOMA-IR} = \frac{\text{Glycémie}_{\text{mmol/L}} \times \text{Insuline}_{\mu\text{UI/mL}}}{22{,}5}`,
    whatItMeasures: {
      en: 'Homeostasis Model Assessment of Insulin Resistance estimates fasting hepatic insulin resistance from simultaneous fasting glucose and insulin.',
      fr: "Estime l’insulinorésistance hépatique à jeun à partir de la glycémie et de l’insulinémie mesurées simultanément à jeun. Il s’élève souvent des années avant la glycémie ou l’HbA1c.",
    },
    causes: {
      en: [
        'Hepatic and visceral lipid accumulation impairing insulin signaling',
        'High glycemic-load diets, frequent snacking, sedentariness, and low skeletal muscle mass',
        'Sleep deprivation, chronic stress (cortisol), acute infection, or non-fasting sampling',
      ],
      fr: [
        'Accumulation de lipides hépatiques et viscéraux altérant la signalisation de l’insuline',
        'Alimentation à forte charge glycémique, grignotage fréquent, sédentarité et faible masse musculaire',
        'Manque de sommeil, stress chronique (cortisol), infection aiguë ou prélèvement non strictement à jeun',
      ],
    },
    levers: {
      en: [
        'Resistance training + post-meal walking directly enhance insulin-independent muscle glucose uptake (GLUT4)',
        'Reduce refined carbohydrates, sugary drinks, and late-night eating; favor fiber, protein, and minimally processed foods',
        'Modest visceral fat reduction (even 5–7% body weight if excess fat is present) markedly lowers HOMA-IR',
        'Prioritize 7–9 h of consistent, quality sleep',
      ],
      fr: [
        'Renforcement musculaire + marche après les repas (stimule la captation musculaire du glucose indépendamment de l’insuline via GLUT4)',
        'Réduire glucides raffinés, boissons sucrées et repas tardifs ; privilégier fibres, protéines et aliments bruts',
        'Une baisse modérée de la graisse viscérale améliore fortement la sensibilité hépatique à l’insuline',
        'Veiller à un sommeil régulier et suffisant (7–9 h)',
      ],
    },
    whenToDiscuss: {
      en: 'If HOMA-IR is repeatedly ≥ 2.5 (true fasting), discussing HbA1c, liver enzymes, and fasting lipids with a physician is valuable.',
      fr: "Si le HOMA-IR reste ≥ 2,5 sur un vrai bilan à jeun, il est pertinent de le croiser avec l’HbA1c et le bilan hépatique avec son médecin.",
    },
  },

  quicki: {
    latexEn: String.raw`\text{QUICKI} = \frac{1}{\log_{10}\!\left(\text{Insulin}_{\mu\text{IU/mL}}\right) + \log_{10}\!\left(\text{Glucose}_{\text{mg/dL}}\right)}`,
    latexFr: String.raw`\text{QUICKI} = \frac{1}{\log_{10}\!\left(\text{Insuline}_{\mu\text{UI/mL}}\right) + \log_{10}\!\left(\text{Glycémie}_{\text{mg/dL}}\right)}`,
    whatItMeasures: {
      en: 'Quantitative Insulin Sensitivity Check Index — inverse logarithmic counterpart of HOMA-IR. Higher values mean BETTER insulin sensitivity.',
      fr: "Indice quantitatif de sensibilité à l’insuline — pendant logarithmique inverse du HOMA-IR. Plus la valeur est HAUTE, meilleure est la sensibilité à l’insuline.",
    },
    causes: {
      en: [
        'Low QUICKI (< 0.339) reflects the exact same insulin resistance drivers as elevated HOMA-IR: visceral fat, refined sugars, sedentariness, poor sleep, or non-fasting blood draw',
      ],
      fr: [
        'Un QUICKI bas (< 0,339) traduit les mêmes mécanismes d’insulinorésistance qu’un HOMA-IR élevé : graisse viscérale, sucres raffinés, sédentarité, manque de sommeil ou jeûne incomplet',
      ],
    },
    levers: {
      en: [
        'Aerobic + resistance training, higher dietary fiber, cutting refined sugars/liquid calories, improving sleep, and reducing visceral adiposity',
      ],
      fr: [
        'Endurance + musculation, augmentation des fibres, diminution des sucres raffinés/boissons sucrées, sommeil de qualité et réduction de la graisse viscérale',
      ],
    },
    whenToDiscuss: {
      en: 'Interpret alongside HOMA-IR, TyG, and HbA1c; confirm strict 10–12 h fasting before interpreting a low score.',
      fr: "À interpréter conjointement avec le HOMA-IR, le TyG et l’HbA1c, après vérification d’un jeûne strict de 10–12 h.",
    },
  },

  tyg: {
    latexEn: String.raw`\text{TyG} = \ln\!\left(\frac{\text{TG}_{\text{mg/dL}} \times \text{Fasting Glucose}_{\text{mg/dL}}}{2}\right)`,
    latexFr: String.raw`\text{TyG} = \ln\!\left(\frac{\text{Triglycérides}_{\text{mg/dL}} \times \text{Glycémie}_{\text{mg/dL}}}{2}\right)`,
    whatItMeasures: {
      en: 'The Triglyceride-Glucose (TyG) index is a well-validated surrogate of insulin resistance and cardiometabolic load combining fasting triglycerides and fasting blood glucose — without needing an insulin assay.',
      fr: "L’indice Triglycérides-Glucose (TyG) est un marqueur validé et accessible d’insulinorésistance et de surcharge métabolique, combinant les triglycérides à jeun et la glycémie à jeun (sans dosage d’insuline).",
    },
    causes: {
      en: [
        'High fasting triglycerides driven by excess free sugars, fructose, refined carbohydrates, alcohol, or caloric surplus (hepatic de novo lipogenesis)',
        'Elevated fasting glucose due to hepatic insulin resistance or reduced skeletal muscle glucose disposal',
        'Visceral / hepatic fat accumulation and physical inactivity',
        'Pre-analytical artifact: blood sample drawn with < 10–12 h fasting, or heavy/alcoholic meal the night before',
        'Poor sleep, acute stress, or certain medications (corticosteroids, some beta-blockers, retinoids)',
      ],
      fr: [
        'Triglycérides élevés stimulés par un excès de sucres rapides, fructose, glucides raffinés, alcool ou surplus calorique (lipogenèse hépatique)',
        'Glycémie à jeun élevée traduisant une insulinorésistance hépatique ou une moindre captation musculaire du glucose',
        'Accumulation de graisse viscérale / hépatique et sédentarité',
        'Biais pré-analytique très fréquent : jeûne inférieur à 10–12 h, ou repas riche/alcoolisé la veille au soir',
        'Manque de sommeil, stress aigu, ou certains traitements (corticoïdes, certains bêtabloquants, rétinoïdes)',
      ],
    },
    levers: {
      en: [
        'Check first whether triglycerides or glucose (or both) are driving the index up — triglycerides usually respond fastest',
        'Cut liquid sugars, fruit juices, refined flour, sweets, and alcohol: fasting TG often falls 20–40% within 4–8 weeks',
        'Regular aerobic exercise + resistance training (2–4×/week) and 15-min walks after meals improve both glucose and triglyceride clearance',
        'Increase soluble fiber (legumes, oats, vegetables) and marine omega-3s (sardines, mackerel, salmon)',
        'Retest after a strict 10–12 h water-only fast and normal dinner the evening prior',
      ],
      fr: [
        'Identifier d’abord si la hausse vient surtout des triglycérides, de la glycémie, ou des deux (les triglycérides répondent en général très vite)',
        'Réduire nettement les sucres libres, jus/sodas, farines raffinées et l’alcool : les triglycérides chutent souvent de 20 à 40 % en 4 à 8 semaines',
        'Pratiquer endurance + renforcement musculaire (et marcher 15 min après les repas) pour améliorer l’élimination du glucose et des triglycérides',
        'Augmenter les fibres solubles (légumineuses, avoine, légumes) et les oméga-3 marins (sardines, maquereau, saumon)',
        'Vérifier sur un contrôle ultérieur avec un jeûne strict de 10–12 h (eau uniquement) et un dîner habituel sans alcool la veille',
      ],
    },
    whenToDiscuss: {
      en: 'If TyG remains ≥ 8.8 (and especially ≥ 9.0–9.5) on a verified fasting blood test, discussing HbA1c, fasting insulin, liver enzymes (ALT/GGT), and full lipid profile with a doctor helps rule out prediabetes, fatty liver, or hypertriglyceridemia.',
      fr: "Si le TyG reste ≥ 8,8 (et a fortiori autour de 9,0–9,5) sur un prélèvement strictement à jeun, il est utile d’évoquer avec un médecin un contrôle d’HbA1c, d’ALAT/GGT et du bilan lipidique complet pour écarter un prédiabète, une stéatose hépatique ou une hypertriglycéridémie.",
    },
  },

  non_hdl_cholesterol: {
    latexEn: String.raw`\text{Non-HDL-C} = \text{Total Cholesterol} - \text{HDL-C}`,
    latexFr: String.raw`\text{Cholestérol non-HDL} = \text{Cholestérol total} - \text{HDL-c}`,
    whatItMeasures: {
      en: 'Captures ALL atherogenic apolipoprotein-B-containing lipoproteins (LDL, VLDL, IDL, remnants, Lp(a)) in a single number — often more informative than LDL-C alone when triglycerides are elevated.',
      fr: "Regroupe en un seul chiffre TOUTES les lipoprotéines athérogènes contenant l’ApoB (LDL, VLDL, remnants, Lp(a)) — souvent plus pertinent que le LDL seul lorsque les triglycérides sont élevés.",
    },
    causes: {
      en: [
        'High saturated and trans fat intake reducing hepatic LDL-receptor clearance',
        'Elevated triglyceride-rich remnant particles (driven by refined sugars, alcohol, insulin resistance)',
        'Genetic factors (e.g. familial hypercholesterolemia, elevated Lp(a)) or hypothyroidism',
      ],
      fr: [
        'Apport élevé en acides gras saturés et trans réduisant l’épuration hépatique du LDL',
        'Excès de particules riches en triglycérides (sucres raffinés, alcool, insulinorésistance)',
        'Terrain génétique (hypercholestérolémie familiale, Lp(a) élevée) ou hypothyroïdie',
      ],
    },
    levers: {
      en: [
        'Replace saturated fats (butter, fatty meats, pastries, coconut/palm oil) with unsaturated fats (olive oil, rapeseed oil, nuts, fatty fish)',
        'Increase viscous soluble fiber (oats, barley, psyllium, legumes — binds intestinal bile acids and lowers ApoB/LDL)',
        'Address triglycerides if elevated (cut free sugars and alcohol) and maintain regular aerobic exercise',
      ],
      fr: [
        'Remplacer une part des graisses saturées (beurre, charcuteries, viennoiseries, huile de coco/palme) par des graisses insaturées (huile d’olive, colza, noix, poissons gras)',
        'Augmenter les fibres solubles visqueuses (avoine, orge, psyllium, légumineuses) qui réduisent l’absorption du cholestérol',
        'Faire baisser les triglycérides si élevés (moins de sucres libres et d’alcool) et pratiquer une activité physique régulière',
      ],
    },
    whenToDiscuss: {
      en: 'ESC targets depend on global cardiovascular risk (SCORE2). Persistent values ≥ 4.1 mmol/L (160 mg/dL) — or adding ApoB & Lp(a) once — are good topics for a medical checkup.',
      fr: "Les cibles ESC dépendent du risque cardiovasculaire global (SCORE2). Au-delà de 4,1 mmol/L (1,60 g/L), un dosage d’ApoB / Lp(a) et un point médical sont pertinents.",
    },
  },

  tg_hdl_ratio: {
    latexEn: String.raw`\text{TG/HDL}_{\text{molar}} = \frac{\text{TG}_{\text{mmol/L}}}{\text{HDL-C}_{\text{mmol/L}}}`,
    latexFr: String.raw`\text{TG/HDL}_{\text{molaire}} = \frac{\text{TG}_{\text{mmol/L}}}{\text{HDL-c}_{\text{mmol/L}}}`,
    whatItMeasures: {
      en: 'Molar ratio of triglycerides to HDL cholesterol — a classic marker of atherogenic dyslipidemia (small dense LDL predominance) and insulin resistance.',
      fr: "Rapport molaire entre triglycérides et cholestérol HDL — marqueur classique de dyslipidémie athérogène (prédominance de LDL petites et denses) et d’insulinorésistance.",
    },
    causes: {
      en: [
        'High fasting triglycerides (free sugars, fructose, alcohol, visceral fat, insulin resistance)',
        'Low HDL-C (sedentariness, smoking, abdominal adiposity, genetics)',
        'Non-fasting blood draw artificially increasing triglycerides',
      ],
      fr: [
        'Triglycérides élevés (sucres libres, fructose, alcool, graisse viscérale, insulinorésistance)',
        'HDL bas (sédentarité, tabagisme, adiposité abdominale, génétique)',
        'Prélèvement réalisé sans jeûne strict',
      ],
    },
    levers: {
      en: [
        'Aerobic + resistance training raises HDL-C while rapidly lowering triglycerides',
        'Reduce refined carbohydrates, sugary drinks, and alcohol; include omega-3-rich fish and olive oil',
        'Quit smoking if applicable (smoking directly suppresses HDL-C)',
      ],
      fr: [
        'Endurance + musculation : augmente le HDL-c et abaisse rapidement les triglycérides',
        'Réduire glucides raffinés, boissons sucrées et alcool ; privilégier poissons gras et huile d’olive',
        'Arrêt du tabac le cas échéant (le tabac abaisse directement le HDL-c)',
      ],
    },
    whenToDiscuss: {
      en: 'If persistently ≥ 1.7 (molar, ≈ 3.9 in mg/dL), consider checking ApoB, HbA1c, and blood pressure.',
      fr: "Si le rapport reste ≥ 1,7 (molaire), il est pertinent de le croiser avec l’ApoB, l’HbA1c et la tension artérielle.",
    },
  },

  tc_hdl_ratio: {
    latexEn: String.raw`\text{TC/HDL} = \frac{\text{Total Cholesterol}}{\text{HDL-C}}`,
    latexFr: String.raw`\text{CT/HDL} = \frac{\text{Cholestérol total}}{\text{HDL-c}}`,
    whatItMeasures: {
      en: 'Castelli Risk Index I comparing total circulating cholesterol against the protective HDL fraction.',
      fr: "Indice athérogène de Castelli I comparant le cholestérol total circulant à la fraction HDL.",
    },
    causes: {
      en: [
        'Elevated LDL-C or triglyceride-rich lipoproteins (Non-HDL-C)',
        'Low HDL-C due to inactivity, smoking, insulin resistance, or genetics',
      ],
      fr: [
        'Élévation du LDL-c ou des lipoprotéines riches en triglycérides (non-HDL)',
        'HDL bas lié à la sédentarité, au tabagisme, à l’insulinorésistance ou à la génétique',
      ],
    },
    levers: {
      en: [
        'Lower atherogenic ApoB/LDL via soluble fiber and shifting from saturated to unsaturated fats',
        'Raise HDL-C and lower TG via consistent aerobic exercise and reducing refined sugars/smoking',
      ],
      fr: [
        'Réduire le cholestérol athérogène via fibres solubles et remplacement des graisses saturées par des insaturées',
        'Soutenir le HDL-c par l’activité d’endurance régulière et l’arrêt du tabac',
      ],
    },
    whenToDiscuss: {
      en: 'Modern guidelines (ESC) prioritize Non-HDL-C and ApoB over ratios alone; discuss if ≥ 5.0 alongside overall risk.',
      fr: "Les recommandations ESC privilégient aujourd’hui le non-HDL-c et l’ApoB plutôt que le ratio seul ; à discuter si ≥ 5,0.",
    },
  },

  ldl_hdl_ratio: {
    latexEn: String.raw`\text{LDL/HDL} = \frac{\text{LDL-C}}{\text{HDL-C}}`,
    latexFr: String.raw`\text{LDL/HDL} = \frac{\text{LDL-c}}{\text{HDL-c}}`,
    whatItMeasures: {
      en: 'Castelli Risk Index II contrasting atherogenic LDL cholesterol against HDL cholesterol.',
      fr: "Indice de Castelli II mettant en regard le cholestérol LDL et le cholestérol HDL.",
    },
    causes: {
      en: ['High LDL-C (saturated fat intake, genetics, hypothyroidism) and/or low HDL-C'],
      fr: ['LDL-c élevé (graisses saturées, génétique, hypothyroïdie) et/ou HDL-c bas'],
    },
    levers: {
      en: ['Dietary soluble fiber, unsaturated fats in place of saturated fats, regular aerobic training'],
      fr: ['Fibres solubles, graisses insaturées à la place des saturées, entraînement d’endurance régulier'],
    },
    whenToDiscuss: {
      en: 'Interpret alongside absolute LDL-C, Non-HDL-C, and ApoB rather than as a standalone target.',
      fr: "À lire en complément du LDL-c absolu, du non-HDL-c et de l’ApoB plutôt que comme cible isolée.",
    },
  },

  pulse_pressure: {
    latexEn: String.raw`\text{PP} = \text{SBP}_{\text{mmHg}} - \text{DBP}_{\text{mmHg}}`,
    latexFr: String.raw`\text{PP} = \text{PAS}_{\text{mmHg}} - \text{PAD}_{\text{mmHg}}`,
    whatItMeasures: {
      en: 'Difference between systolic and diastolic blood pressure. A widened pulse pressure (≥ 60 mmHg at rest) is an indirect marker of increased large-artery stiffness.',
      fr: "Écart entre la pression artérielle systolique et diastolique. Une pression pulsée élargie au repos (≥ 60 mmHg) est un marqueur indirect de rigidité des grosses artères.",
    },
    causes: {
      en: [
        'Arterial stiffening (aging, prolonged hypertension, hyperglycemia, smoking)',
        'Transient elevation from acute anxiety, caffeine, exercise, or measuring without 5 minutes of seated rest',
        'Less commonly: hyperthyroidism, anemia, or aortic valve regurgitation',
      ],
      fr: [
        'Rigidité artérielle (âge, hypertension prolongée, hyperglycémie, tabagisme)',
        'Élévation ponctuelle liée au stress, à la caféine, à un effort récent ou à une mesure sans 5 min de repos',
        'Plus rarement : hyperthyroïdie, anémie ou insuffisance aortique',
      ],
    },
    levers: {
      en: [
        'Standardize home BP measurements: seated 5 min, back supported, arm at heart level, no caffeine/nicotine 30 min prior',
        'Aerobic exercise, reducing excess sodium, increasing dietary potassium (vegetables/fruits), and good sleep improve arterial compliance',
      ],
      fr: [
        'Standardiser l’automesure tensionnelle : assis 5 min au calme, bras au niveau du cœur, sans caféine ni tabac dans les 30 min',
        'Endurance régulière, réduction de l’excès de sel, apports en potassium (légumes/fruits) et bon sommeil améliorent la souplesse artérielle',
      ],
    },
    whenToDiscuss: {
      en: 'Consistently widened pulse pressure (≥ 60 mmHg across several resting days) merits discussion during a routine medical visit.',
      fr: "Une pression pulsée durablement ≥ 60 mmHg sur plusieurs jours d’automesure au repos mérite un avis médical.",
    },
  },

  map_estimate: {
    latexEn: String.raw`\text{MAP} \approx \text{DBP} + \frac{\text{SBP} - \text{DBP}}{3}`,
    latexFr: String.raw`\text{PAM} \approx \text{PAD} + \frac{\text{PAS} - \text{PAD}}{3}`,
    whatItMeasures: {
      en: 'Approximate Mean Arterial Pressure — average driving pressure perfusing vital organs across the cardiac cycle (assuming normal resting heart rate).',
      fr: "Pression artérielle moyenne estimée — pression moyenne de perfusion des organes vitaux au cours du cycle cardiaque (au repos).",
    },
    causes: {
      en: [
        'Elevated MAP (≥ 100 mmHg): high systemic vascular resistance, excess sodium, stress, excess weight, alcohol, or sleep apnea',
        'Low MAP (< 70 mmHg): dehydration, endurance-trained resting physiology (often benign if asymptomatic), or antihypertensive over-treatment',
      ],
      fr: [
        'PAM élevée (≥ 100 mmHg) : résistances vasculaires augmentées, excès de sel, stress, surpoids, alcool ou apnée du sommeil',
        'PAM basse (< 70 mmHg) : déshydratation, profil sportif d’endurance (souvent bénin sans symptômes) ou traitement hypotenseur trop fort',
      ],
    },
    levers: {
      en: [
        'If elevated: reduce excess sodium (< 5–6 g salt/day), increase potassium-rich whole foods, limit alcohol, regular aerobic + isometric exercise, manage sleep/stress',
        'If low with dizziness: check hydration and review any blood-pressure-lowering medications',
      ],
      fr: [
        'Si élevée : limiter l’excès de sel (< 5–6 g/j), augmenter les végétaux riches en potassium, limiter l’alcool, pratiquer endurance/exercice isométrique, soigner sommeil et stress',
        'Si basse avec vertiges : vérifier l’hydratation et discuter d’éventuels traitements hypotenseurs',
      ],
    },
    whenToDiscuss: {
      en: 'Persistent resting BP ≥ 135/85 mmHg (home) or MAP ≥ 100 mmHg should be reviewed with a physician using a 3-day home BP log.',
      fr: "Une tension au repos durablement ≥ 135/85 mmHg (ou PAM ≥ 100 mmHg) gagne à être partagée avec un médecin sur la base d’un relevé sur 3 jours.",
    },
  },

  score2: {
    latexEn: String.raw`\text{SCORE2}_{10\text{y}} = f_{\text{ESC, region, sex}}\!\left(\text{Age},\,\text{Smoking},\,\text{SBP},\,\text{Non-HDL-C}\right)`,
    latexFr: String.raw`\text{SCORE2}_{10\text{ ans}} = f_{\text{ESC, région, sexe}}\!\left(\text{Âge},\,\text{Tabac},\,\text{PAS},\,\text{Non-HDL-c}\right)`,
    whatItMeasures: {
      en: 'European Society of Cardiology (2021) competing-risk model estimating 10-year probability of a first fatal or non-fatal cardiovascular event (ages 40–69, primary prevention).',
      fr: "Modèle de la Société Européenne de Cardiologie (ESC 2021) estimant le risque à 10 ans de premier événement cardiovasculaire fatal ou non fatal (40–69 ans, prévention primaire).",
    },
    causes: {
      en: [
        'Non-modifiable drivers: age, biological sex, European regional baseline risk',
        'Modifiable drivers inside the model: current smoking, systolic blood pressure, and Non-HDL cholesterol',
        'Risk modifiers outside the equation: family history, Lp(a), hs-CRP, kidney function (eGFR/uACR), and visceral obesity',
      ],
      fr: [
        'Facteurs non modifiables : âge, sexe biologique, région européenne de référence',
        'Facteurs modifiables du modèle : tabagisme actif, pression artérielle systolique et cholestérol non-HDL',
        'Modulateurs hors équation : antécédents familiaux, Lp(a), CRP-us, fonction rénale (DFGe/RAC) et adiposité viscérale',
      ],
    },
    levers: {
      en: [
        'Smoking cessation is the single largest modifiable drop in 10-year cardiovascular risk',
        'Maintaining resting systolic BP < 120–130 mmHg and favorable Non-HDL-C / ApoB through nutrition, exercise, and medical follow-up when indicated',
      ],
      fr: [
        'L’arrêt du tabac constitue le levier individuel le plus puissant sur le risque à 10 ans',
        'Maintenir une PAS de repos < 120–130 mmHg et un non-HDL-c / ApoB favorable via hygiène de vie et suivi médical si indiqué',
      ],
    },
    whenToDiscuss: {
      en: 'ESC uses age-stratified thresholds (e.g. ≥ 2.5% high / ≥ 7.5% very high under 50) to guide preventive discussions with a physician.',
      fr: "L’ESC utilise des seuils stratifiés par âge (ex. ≥ 2,5 % élevé / ≥ 7,5 % très élevé avant 50 ans) pour guider les échanges préventifs avec un médecin.",
    },
  },

  score2_op: {
    latexEn: String.raw`\text{SCORE2-OP}_{10\text{y}} = f_{\text{ESC, 70--89}}\!\left(\text{Age},\,\text{Smoking},\,\text{SBP},\,\text{Non-HDL-C}\right)`,
    latexFr: String.raw`\text{SCORE2-OP}_{10\text{ ans}} = f_{\text{ESC, 70--89}}\!\left(\text{Âge},\,\text{Tabac},\,\text{PAS},\,\text{Non-HDL-c}\right)`,
    whatItMeasures: {
      en: 'European Society of Cardiology model specifically calibrated for older adults aged 70–89, accounting for competing non-cardiovascular risks.',
      fr: "Modèle ESC spécifiquement calibré pour les adultes de 70 à 89 ans, intégrant les risques compétitifs non cardiovasculaires.",
    },
    causes: {
      en: ['Age, systolic blood pressure, Non-HDL cholesterol, smoking status, and regional risk profile'],
      fr: ['Âge, pression artérielle systolique, cholestérol non-HDL, tabagisme et région de risque'],
    },
    levers: {
      en: ['Safe blood pressure control, physical mobility/strength preservation, balanced Mediterranean-style nutrition, and smoking cessation'],
      fr: ['Contrôle tensionnel adapté, préservation de la mobilité et de la force musculaire, alimentation de type méditerranéen et arrêt du tabac'],
    },
    whenToDiscuss: {
      en: 'Always interpret with a physician considering frailty, comorbidities, and individual preventive benefit.',
      fr: "Toujours interpréter avec un médecin en tenant compte de l’état général, des comorbidités et du bénéfice individuel.",
    },
  },
};
