import type { IndicatorSnapshotItem, ReferenceBand, UniversalStatus } from '../types/api';
import type { IndicatorEducationEntry } from './indicatorEducation';

/**
 * Hardcoded general educational information, causes, evidence-based levers,
 * and standard clinical reference spectrum bands for primary directly-measured
 * physiological parameters displayed on the Overview hub and detail modals.
 *
 * Purely informational / educational — does not replace medical advice.
 */

export const RAW_METRIC_EDUCATION: Record<string, IndicatorEducationEntry> = {
  fasting_glucose: {
    latexEn: '',
    latexFr: '',
    whatItMeasures: {
      en: 'Concentration of glucose (sugar) in blood after at least 8 hours without caloric intake. Reflects overnight hepatic glucose output and basal insulin action.',
      fr: "Concentration de glucose (sucre) dans le sang après au moins 8 heures de jeûne. Elle reflète la régulation basale du sucre par le foie et l'insuline au repos.",
    },
    causes: {
      en: [
        'Insulin resistance linked to excess visceral fat, sedentariness, or high intake of refined sugars',
        'Poor sleep, acute psychological stress, or morning cortisol surge ("dawn phenomenon")',
        'Insufficient fasting (< 8 h), late heavy meal, or certain medications (corticosteroids)',
        'Low values (< 3.9 mmol/L / < 70 mg/dL): prolonged fasting, intense exercise without refueling, or hypoglycemic agents',
      ],
      fr: [
        "Résistance à l'insuline favorisée par l'excès de graisse abdominale, la sédentarité ou les apports élevés en sucres raffinés",
        'Manque de sommeil, stress aigu ou pic matinal de cortisol (phénomène de l’aube)',
        'Jeûne incomplet (< 8 h), repas tardif très riche la veille ou certains médicaments (corticoïdes)',
        'Valeurs basses (< 3,9 mmol/L ou < 0,70 g/L) : jeûne prolongé, effort intense ou traitement hypoglycémiant',
      ],
    },
    levers: {
      en: [
        'Regular physical activity (walking after meals + resistance training) increases muscle glucose uptake independently of insulin',
        'Prioritize dietary fiber (vegetables, legumes, whole grains), adequate protein, and limit sugary drinks & ultra-processed carbs',
        'Protect 7–8 h of consistent sleep and avoid late-night high-glycemic snacks before morning labs',
        'Reduce abdominal adiposity if waist-to-height ratio (WHtR) is ≥ 0.50',
      ],
      fr: [
        'Activité physique régulière (marche après les repas + renforcement musculaire) : les muscles consomment directement le glucose',
        'Privilégier les fibres (légumes, légumineuses, céréales complètes), des protéines suffisantes et limiter les boissons sucrées et sucres rapides',
        'Maintenir 7 à 8 h de sommeil régulier et éviter les repas tardifs très sucrés avant une prise de sang',
        'Réduire le tour de taille si le rapport taille/stature (WHtR) dépasse 0,50',
      ],
    },
    whenToDiscuss: {
      en: 'Standard ADA thresholds: < 5.6 mmol/L (< 100 mg/dL) normal; 5.6–6.9 mmol/L impaired fasting glucose (prediabetes); ≥ 7.0 mmol/L diabetic threshold (to be confirmed on a repeat test with a physician alongside HbA1c).',
      fr: 'Repères ADA : < 5,6 mmol/L (< 1,00 g/L) normal ; 5,6 à 6,9 mmol/L (1,00 à 1,25 g/L) hyperglycémie modérée à jeun ; ≥ 7,0 mmol/L (≥ 1,26 g/L) seuil diabétique à confirmer par un second prélèvement avec votre médecin (en lien avec l’HbA1c).',
    },
  },

  hba1c: {
    latexEn: '',
    latexFr: '',
    whatItMeasures: {
      en: 'Percentage of hemoglobin bound to glucose, reflecting your average blood sugar exposure over the preceding 2 to 3 months (the lifespan of red blood cells).',
      fr: "Pourcentage d'hémoglobine liée au glucose : reflète la moyenne de vos glycémies sur les 2 à 3 derniers mois (durée de vie des globules rouges), sans dépendre du jeûne du jour.",
    },
    causes: {
      en: [
        'Repeated post-meal blood glucose spikes or elevated fasting glucose over several weeks',
        'Insulin resistance, abdominal adiposity, low daily movement, and frequent refined carbohydrates',
        'Non-glycemic confounders: iron-deficiency anemia can falsely raise HbA1c, while hemolysis or recent blood loss can lower it',
      ],
      fr: [
        'Pics glycémiques répétés après les repas ou glycémie à jeun élevée sur plusieurs semaines',
        'Résistance à l’insuline, graisse abdominale, sédentarité et consommation fréquente de glucides raffinés',
        'Facteurs non glycémiques possibles : une carence en fer peut légèrement surestimer l’HbA1c, et une anémie hémolytique la sous-estimer',
      ],
    },
    levers: {
      en: [
        '10–20 min brisk walk after the largest meals substantially blunts post-prandial glucose peaks',
        'Combine resistance training (builds glucose-storing muscle mass) with weekly aerobic exercise',
        'Pair carbohydrates with fiber, protein, and healthy fats rather than eating refined sugars alone',
        'Re-test every 3 months to observe real trend changes',
      ],
      fr: [
        'Une marche de 10 à 20 minutes après les repas principaux réduit nettement les pics de glycémie post-prandiaux',
        'Associer musculation (augmente la capacité de stockage musculaire du glucose) et endurance',
        'Éviter les sucres rapides isolés : associer les glucides à des fibres, protéines et bonnes graisses',
        'Contrôler l’évolution tous les 3 mois (délai physiologique de renouvellement des globules rouges)',
      ],
    },
    whenToDiscuss: {
      en: 'ADA thresholds: < 5.7% normal; 5.7–6.4% prediabetes range; ≥ 6.5% diabetes diagnostic range. Discuss values ≥ 5.7% with a physician for structured follow-up.',
      fr: 'Repères ADA : < 5,7 % normal ; 5,7 à 6,4 % zone de prédiabète ; ≥ 6,5 % seuil diabétique. À partir de 5,7 %, un point avec un médecin permet de définir un suivi adapté.',
    },
  },

  weight: {
    latexEn: '',
    latexFr: '',
    whatItMeasures: {
      en: 'Total body mass combining skeletal muscle, fat mass, bone, organs, and body water. Useful for longitudinal trend tracking, but cannot distinguish fat loss from muscle loss on its own.',
      fr: "Masse corporelle totale réunissant muscles, graisse, os, organes et eau corporelle. Indispensable en suivi longitudinal, mais ne distingue pas à lui seul la graisse du muscle ni les variations d'eau.",
    },
    causes: {
      en: [
        'Long-term energy balance (sustained caloric surplus or deficit)',
        'Day-to-day water shifts (±1–2 kg) from sodium intake, carbohydrate glycogen storage, hydration, or intense workouts',
        'Changes in skeletal muscle mass from strength training or prolonged inactivity',
      ],
      fr: [
        'Bilan énergétique sur la durée (excédent ou déficit calorique prolongé)',
        'Fluctuations hydriques quotidiennes (±1 à 2 kg) liées au sel, au glycogène, à l’hydratation ou à une séance sportive',
        'Évolution de la masse musculaire (renforcement musculaire ou période d’inactivité)',
      ],
    },
    levers: {
      en: [
        'Weigh under consistent conditions (morning, fasted, after using the restroom) and watch the 7–14 day trend rather than single-day noise',
        'Always cross-check weight trends with waist circumference and body composition (fat mass vs. lean mass)',
        'Avoid crash diets that deplete lean muscle mass; prioritize adequate protein and resistance exercise',
      ],
      fr: [
        'Se peser dans des conditions identiques (le matin à jeun, après passage aux toilettes) et observer la tendance sur 2 à 4 semaines plutôt qu’une seule pesée',
        'Toujours croiser le poids avec le tour de taille et la composition corporelle (masse grasse vs masse maigre)',
        'Préserver la masse musculaire lors d’une baisse de poids (apports protéiques suffisants + renforcement musculaire)',
      ],
    },
    whenToDiscuss: {
      en: 'Unintentional weight loss or gain > 5% over 3–6 months warrants medical evaluation.',
      fr: 'Une perte ou prise de poids involontaire supérieure à 5 % en 3 à 6 mois justifie un avis médical.',
    },
  },

  waist_circumference: {
    latexEn: '',
    latexFr: '',
    whatItMeasures: {
      en: 'Direct measure of abdominal girth and one of the simplest, strongest bedside indicators of visceral (intra-abdominal) adipose tissue.',
      fr: "Mesure directe de la circonférence abdominale : c'est l'un des meilleurs indicateurs simples et fiables de la graisse viscérale (autour des organes internes).",
    },
    causes: {
      en: [
        'Visceral fat accumulation driven by positive energy balance, refined sugars, alcohol, and low physical activity',
        'Chronic stress / elevated cortisol and short sleep (< 6–7 h)',
        'Temporary bloating or inconsistent tape placement on the abdomen',
      ],
      fr: [
        'Accumulation de graisse viscérale liée à un excédent énergétique, aux sucres raffinés, à l’alcool et à la sédentarité',
        'Stress chronique (cortisol) et sommeil insuffisant (< 6–7 h)',
        'Ballonnements ponctuels ou variation de position du mètre ruban',
      ],
    },
    levers: {
      en: [
        'Aerobic exercise (150–300 min/week moderate intensity) + resistance training selectively mobilize visceral fat',
        'Reduce alcohol, liquid calories/sodas, and ultra-processed foods',
        'Measure at the exact same anatomical landmark: midpoint between lowest rib and iliac crest, morning fasted, end of gentle exhale',
      ],
      fr: [
        'Endurance régulière (marche rapide, vélo, course) + musculation : la graisse viscérale diminue souvent avant même que la balance ne bouge beaucoup',
        'Limiter l’alcool, les boissons sucrées et les produits ultra-transformés',
        'Mesurer toujours au même repère : à mi-chemin entre la dernière côte et le haut de la hanche, le matin à jeun, en fin d’expiration douce',
      ],
    },
    whenToDiscuss: {
      en: 'WHO risk cut-offs: Men ≥ 94 cm (increased), ≥ 102 cm (substantially increased); Women ≥ 80 cm (increased), ≥ 88 cm (substantially increased).',
      fr: 'Repères OMS : Homme < 94 cm favorable, 94–101 cm à surveiller, ≥ 102 cm risque élevé ; Femme < 80 cm favorable, 80–87 cm à surveiller, ≥ 88 cm risque élevé.',
    },
  },

  body_fat_percentage: {
    latexEn: '',
    latexFr: '',
    whatItMeasures: {
      en: 'Proportion of total body mass composed of adipose tissue. More informative than BMI because two people with identical BMI can have very different fat-to-muscle ratios.',
      fr: "Pourcentage du poids total constitué de tissu adipeux. Beaucoup plus pertinent que l'IMC seul, car deux personnes de même poids peuvent avoir des proportions très différentes de muscle et de graisse.",
    },
    causes: {
      en: [
        'Excess adipose accumulation from long-term caloric surplus or low activity',
        'Low lean muscle mass (can produce a high body fat % even at a normal weight — "normal-weight obesity")',
        'Measurement bias: consumer BIA scales fluctuate ±2–4% with hydration, salt, meals, and skin temperature',
      ],
      fr: [
        'Stockage adipeux progressif lié au bilan énergétique et à la sédentarité',
        'Faible masse musculaire (peut donner un % de masse grasse élevé même à poids normal)',
        'Variabilité des balances impédancemètres (BIA) : ±2 à 4 % selon l’hydratation, l’heure et les repas',
      ],
    },
    levers: {
      en: [
        'Track trends under identical conditions (morning, fasted, dry feet) rather than reacting to single-day readings',
        'Combine modest sustainable caloric deficit with resistance training and adequate protein (1.4–1.8 g/kg/day) to lose fat while preserving muscle',
        'Consider a periodic DXA scan if you want clinical-grade reference calibration',
      ],
      fr: [
        'Suivre la tendance moyenne dans des conditions constantes (le matin à jeun) plutôt qu’une valeur isolée',
        'Associer déficit calorique modéré, musculation et apports protéiques adaptés pour réduire la graisse tout en gardant le muscle',
        'Une densitométrie DXA occasionnelle fournit la référence la plus précise pour calibrer votre suivi',
      ],
    },
    whenToDiscuss: {
      en: 'Very high body fat % alongside elevated waist circumference or abnormal labs warrants a comprehensive metabolic check-up; extremely low body fat (< 5% men / < 12% women) can disrupt hormones and immunity.',
      fr: 'Un taux élevé associé à un tour de taille augmenté ou à des bilans perturbés justifie un point métabolique ; à l’inverse, un taux excessivement bas (< 5 % homme / < 12 % femme) peut perturber l’équilibre hormonal.',
    },
  },

  fat_mass_kg: {
    latexEn: '',
    latexFr: '',
    whatItMeasures: {
      en: 'Absolute mass of adipose tissue in kilograms. Tracking fat mass in kg alongside lean mass in kg shows whether weight changes come from true fat loss or muscle loss.',
      fr: "Masse absolue de tissu adipeux en kilogrammes. La suivre en parallèle de la masse maigre permet de vérifier qu'une perte de poids provient bien de la graisse et non du muscle.",
    },
    causes: {
      en: [
        'Sustained positive energy balance and sedentary habits',
        'BIA scale fluctuations due to hydration affecting estimated fat-free water mass',
      ],
      fr: [
        'Excédent énergétique durable et faible dépense physique',
        'Variations d’hydratation pouvant fausser ponctuellement l’estimation sur balance impédancemètre',
      ],
    },
    levers: {
      en: [
        'Pair with FMI (Fat Mass Index, kg/m²) and waist circumference to interpret relative to your height',
        'Aim for gradual fat reduction (~0.25–0.5 kg/week) while keeping fat-free mass stable',
      ],
      fr: [
        'Comparer avec le FMI (masse grasse / taille²) et le tour de taille pour ajuster à votre stature',
        'Viser une baisse graduelle tout en maintenant stable votre masse non grasse / musculaire',
      ],
    },
    whenToDiscuss: {
      en: 'Discuss persistent high fat mass with metabolic comorbidities (elevated BP, lipids, or glucose) with a healthcare professional.',
      fr: 'En cas de masse grasse élevée associée à une tension, glycémie ou cholestérol augmentés, un suivi médical permet d’évaluer le risque global.',
    },
  },

  fat_free_mass_kg: {
    latexEn: '',
    latexFr: '',
    whatItMeasures: {
      en: 'Total mass of everything other than fat: skeletal muscles, organs, bones, and body water. Preserving fat-free mass is critical for metabolic rate, glucose disposal, and long-term physical autonomy.',
      fr: "Ensemble des tissus non adipeux : muscles, os, organes et eau corporelle. Préserver sa masse non grasse est essentiel pour le métabolisme de base, la sensibilité à l'insuline et la longévité fonctionnelle.",
    },
    causes: {
      en: [
        'Progressive resistance training and sufficient protein build or maintain fat-free mass',
        'Aggressive dieting, prolonged inactivity, aging (sarcopenia), or low protein intake can decrease it',
        'Hydration and glycogen levels shift BIA fat-free mass readings day to day',
      ],
      fr: [
        'Le renforcement musculaire progressif et un apport protéique suffisant maintiennent ou augmentent cette masse',
        'Les régimes trop restrictifs, l’inactivité prolongée ou un manque de protéines peuvent l’éroder',
        'L’hydratation et les réserves de glycogène font varier l’estimation BIA au quotidien',
      ],
    },
    levers: {
      en: [
        'Include 2–3 weekly resistance/strength training sessions targeting major muscle groups',
        'Distribute protein evenly across meals (~1.2–1.6 g/kg reference body weight/day for active adults)',
        'Monitor FFMI (Fat-Free Mass Index) to compare against height-adjusted reference ranges',
      ],
      fr: [
        'Pratiquer 2 à 3 séances hebdomadaires de renforcement musculaire polyarticulaire',
        'Répartir des apports protéiques suffisants sur les repas (~1,2 à 1,6 g/kg/jour selon le niveau d’activité)',
        'Vérifier l’indice FFMI (masse non grasse / taille²) pour situer votre capital musculaire',
      ],
    },
    whenToDiscuss: {
      en: 'Progressive unintentional decline in lean mass or strength should be discussed with a clinician to rule out nutritional, endocrine, or inflammatory causes.',
      fr: 'Une perte involontaire et continue de masse maigre ou de force mérite un avis médical (bilan nutritionnel ou endocrinien).',
    },
  },

  skeletal_muscle_mass_kg: {
    latexEn: '',
    latexFr: '',
    whatItMeasures: {
      en: 'Estimated mass of voluntary skeletal muscles responsible for movement, posture, force production, and the majority of insulin-stimulated glucose uptake.',
      fr: "Masse estimée des muscles squelettiques volontaires : pilier de la force physique, de la posture, du métabolisme énergétique et de la captation du glucose sanguin.",
    },
    causes: {
      en: [
        'Mechanical loading (resistance training) stimulates muscle protein synthesis',
        'Sedentary periods, severe caloric deficits, insufficient protein, or poor sleep accelerate muscle loss',
      ],
      fr: [
        'Le travail en résistance (musculation, exercices au poids du corps) stimule le maintien et la synthèse musculaire',
        'Sédentarité, déficits caloriques trop stricts, protéines insuffisantes ou manque de sommeil favorisent sa diminution',
      ],
    },
    levers: {
      en: [
        'Progressive overload resistance training 2–4×/week',
        'Adequate daily protein intake and restorative sleep (7–8 h)',
        'Track alongside SMI (Skeletal Muscle Index) to verify muscle preservation over time',
      ],
      fr: [
        'Renforcement musculaire progressif 2 à 4 fois par semaine',
        'Apport protéique adapté et sommeil récupérateur (7 à 8 h)',
        'Surveiller en parallèle l’indice SMI (masse musculaire / taille²) dans le temps',
      ],
    },
    whenToDiscuss: {
      en: 'Noticeable loss of muscle mass or strength (sarcopenia risk) warrants clinical and nutritional assessment.',
      fr: 'Une baisse marquée de la masse musculaire ou de la force justifie un bilan clinique et nutritionnel.',
    },
  },

  systolic_bp: {
    latexEn: '',
    latexFr: '',
    whatItMeasures: {
      en: 'Arterial blood pressure during heart contraction (systolic) and relaxation (diastolic). Key modifiable determinant of cardiovascular, cerebrovascular, and kidney health.',
      fr: "Pression exercée par le sang sur la paroi des artères lors de la contraction cardiaque (systolique) et du relâchement (diastolique). C'est un déterminant majeur de la santé cardiovasculaire et rénale.",
    },
    causes: {
      en: [
        'High sodium (salt) intake, low dietary potassium (fruits/vegetables), and ultra-processed foods',
        'Excess visceral adiposity, low physical activity, alcohol consumption, and smoking',
        'Stress, poor sleep / sleep apnea, caffeine just before measurement, or measurement without 5 min seated rest',
      ],
      fr: [
        'Apports élevés en sel (sodium), faibles apports en potassium (légumes, fruits) et plats ultra-transformés',
        'Excès de graisse abdominale, sédentarité, alcool et tabagisme',
        'Stress, manque de sommeil ou apnée du sommeil, caféine juste avant la mesure ou absence de 5 min de repos assis',
      ],
    },
    levers: {
      en: [
        'Reduce sodium (< 5 g salt/day) and increase potassium-rich whole foods (vegetables, legumes, fruits — DASH-style pattern)',
        'Regular aerobic exercise (brisk walking, cycling) + isometric/resistance training typically lowers SBP by 5–8 mmHg',
        'Limit alcohol, prioritize sleep quality, and measure seated after 5 min rest with arm supported at heart level',
      ],
      fr: [
        'Réduire le sel (< 5 g/jour) et augmenter les végétaux riches en potassium (légumes, légumineuses, fruits — modèle DASH)',
        'Activité d’endurance régulière + renforcement : fait souvent baisser la tension systolique de 5 à 8 mmHg',
        'Limiter l’alcool, soigner le sommeil et mesurer assis après 5 min de repos, bras soutenu à hauteur du cœur',
      ],
    },
    whenToDiscuss: {
      en: 'ESC/ESH guidelines: < 120/80 mmHg optimal; 120–129/80–84 normal; 130–139/85–89 high-normal; ≥ 140/90 mmHg hypertension range (consult a physician; seek urgent care if ≥ 180/120 mmHg or with symptoms).',
      fr: 'Repères ESC/ESH : < 120/80 optimal ; 120–129/80–84 normal ; 130–139/85–89 normal-haut ; ≥ 140/90 hypertension (à confirmer en automesure et discuter avec un médecin ; urgence si ≥ 180/120 ou symptômes).',
    },
  },

  resting_heart_rate: {
    latexEn: '',
    latexFr: '',
    whatItMeasures: {
      en: 'Number of heartbeats per minute at complete physical and mental rest. Lower resting rates (typically 50–70 bpm in active adults) generally reflect higher aerobic conditioning and vagal tone.',
      fr: "Nombre de battements du cœur par minute au repos complet. Une fréquence basse (souvent 50 à 70 bpm chez l'adulte actif) traduit généralement une bonne condition aérobie et un bon tonus parasympathique.",
    },
    causes: {
      en: [
        'Elevated RHR: low aerobic fitness, stress, poor sleep, dehydration, fever/infection, caffeine, alcohol, or anemia/thyroid overactivity',
        'Lower RHR (< 55 bpm): common and normal in endurance-trained athletes; occasionally linked to beta-blockers or conduction slowing',
      ],
      fr: [
        'FC au repos élevée : faible entraînement d’endurance, stress, fatigue/manque de sommeil, déshydratation, infection, caféine, alcool, ou parfois anémie/hyperthyroïdie',
        'FC au repos basse (< 55 bpm) : fréquente et normale chez les sportifs d’endurance ; parfois liée à certains traitements (bêtabloquants)',
      ],
    },
    levers: {
      en: [
        'Consistent aerobic training (zone 2 walking, cycling, running, swimming) gradually lowers resting heart rate',
        'Optimize hydration, sleep regularity, stress management, and moderate alcohol/caffeine intake',
        'Measure consistently upon waking or after 5 minutes of quiet seated rest',
      ],
      fr: [
        'Entraînement régulier en endurance fondamentale (marche rapide, vélo, natation, course) : abaisse progressivement la FC au repos',
        'Bonne hydratation, sommeil régulier, gestion du stress et modération sur l’alcool et la caféine',
        'Mesurer toujours dans les mêmes conditions (au réveil ou après 5 min assis au calme)',
      ],
    },
    whenToDiscuss: {
      en: 'Persistent resting heart rate > 100 bpm (tachycardia), < 50 bpm with dizziness/fatigue, or irregular rhythm warrants medical evaluation.',
      fr: 'Une FC au repos durablement > 100 bpm, < 50 bpm avec fatigue/vertiges, ou un pouls irrégulier justifient un avis médical.',
    },
  },

  lipid_profile: {
    latexEn: '',
    latexFr: '',
    whatItMeasures: {
      en: 'Summary of major blood lipoproteins: LDL cholesterol (primary atherogenic particle), HDL cholesterol (reverse transport marker), and triglycerides (energy-carrying lipids strongly linked to insulin sensitivity).',
      fr: "Synthèse des lipides sanguins : cholestérol LDL (principale particule athérogène), cholestérol HDL (transport inverse) et triglycérides (très sensibles au métabolisme glucidique et à l'insuline).",
    },
    causes: {
      en: [
        'High LDL: saturated fats, low soluble fiber, genetics (familial hypercholesterolemia), or hypothyroidism',
        'High Triglycerides / Low HDL: excess refined sugars, alcohol, visceral adiposity, sedentariness, and insulin resistance',
      ],
      fr: [
        'LDL élevé : excès de graisses saturées, manque de fibres solubles, terrain génétique ou hypothyroïdie',
        'Triglycérides élevés / HDL bas : excès de sucres rapides, alcool, graisse abdominale, sédentarité et résistance à l’insuline',
      ],
    },
    levers: {
      en: [
        'To lower LDL: swap butter/fatty processed meats for olive oil, nuts, fatty fish, and increase soluble fiber (oats, psyllium, legumes, apples)',
        'To lower Triglycerides & raise HDL: regular aerobic exercise, reduce alcohol & refined sugars, and reduce visceral waist girth',
        'Cross-check with Non-HDL cholesterol, ApoB (when available), and TG/HDL ratio',
      ],
      fr: [
        'Pour faire baisser le LDL : remplacer les graisses saturées (charcuteries, beurre en excès, viennoiseries) par huile d’olive, noix, poissons gras et augmenter les fibres solubles (avoine, légumineuses, pommes)',
        'Pour baisser les triglycérides et remonter le HDL : endurance régulière, réduction de l’alcool et des sucres raffinés, perte de graisse abdominale',
        'Croiser avec le cholestérol non-HDL, l’ApoB (si dosée) et le ratio TG/HDL',
      ],
    },
    whenToDiscuss: {
      en: 'Optimal LDL targets depend on individual cardiovascular risk (ESC/EAS: generally < 3.0 mmol/L for low risk, stricter for moderate/high risk). Very high LDL (> 4.9 mmol/L) or triglycerides (> 5.6 mmol/L) should be reviewed with a physician.',
      fr: 'Les objectifs LDL dépendent du risque cardiovasculaire global (ESC/EAS : souvent < 3,0 mmol/L soit < 1,16 g/L en risque faible, plus bas si risque modéré/élevé). Un LDL très élevé ou des triglycérides > 2,3 mmol/L méritent un avis médical.',
    },
  },
};

export function evaluateBandStatus(
  value: number | null,
  bands: ReferenceBand[]
): { status: UniversalStatus; labelEn: string; labelFr: string } {
  if (value === null || bands.length === 0) {
    return { status: 'UNKNOWN', labelEn: 'No data', labelFr: 'Aucune donnée' };
  }
  for (const b of bands) {
    const loOk = b.lower_bound === null || value >= b.lower_bound;
    const hiOk =
      b.upper_bound === null
        ? true
        : b.upper_inclusive
          ? value <= b.upper_bound
          : value < b.upper_bound;
    if (loOk && hiOk) {
      return { status: b.status, labelEn: b.label_en, labelFr: b.label_fr };
    }
  }
  return { status: 'UNKNOWN', labelEn: 'Out of band', labelFr: 'Hors intervalle' };
}

export function getFastingGlucoseBands(unit: string): ReferenceBand[] {
  const u = (unit || 'mmol/L').trim().toLowerCase();
  if (u === 'mg/dl') {
    return [
      { lower_bound: null, upper_bound: 70, upper_inclusive: false, status: 'ABNORMAL', label_en: 'Low (Hypoglycemia)', label_fr: 'Basse (Hypoglycémie)', unit: 'mg/dL', reference_category: 'clinical_threshold' },
      { lower_bound: 70, upper_bound: 100, upper_inclusive: false, status: 'FAVORABLE', label_en: 'Normal fasting glucose (ADA)', label_fr: 'Glycémie à jeun normale (ADA)', unit: 'mg/dL', reference_category: 'clinical_threshold' },
      { lower_bound: 100, upper_bound: 126, upper_inclusive: false, status: 'WATCH', label_en: 'Impaired fasting glucose (Prediabetes)', label_fr: 'Hyperglycémie modérée à jeun (Prédiabète)', unit: 'mg/dL', reference_category: 'clinical_threshold' },
      { lower_bound: 126, upper_bound: null, upper_inclusive: false, status: 'CONCERNING', label_en: 'Diabetes threshold (ADA)', label_fr: 'Seuil diabétique (ADA)', unit: 'mg/dL', reference_category: 'clinical_threshold' },
    ];
  }
  if (u === 'g/l') {
    return [
      { lower_bound: null, upper_bound: 0.7, upper_inclusive: false, status: 'ABNORMAL', label_en: 'Low (Hypoglycemia)', label_fr: 'Basse (Hypoglycémie)', unit: 'g/L', reference_category: 'clinical_threshold' },
      { lower_bound: 0.7, upper_bound: 1.0, upper_inclusive: false, status: 'FAVORABLE', label_en: 'Normal fasting glucose (ADA)', label_fr: 'Glycémie à jeun normale (ADA)', unit: 'g/L', reference_category: 'clinical_threshold' },
      { lower_bound: 1.0, upper_bound: 1.26, upper_inclusive: false, status: 'WATCH', label_en: 'Impaired fasting glucose (Prediabetes)', label_fr: 'Hyperglycémie modérée à jeun (Prédiabète)', unit: 'g/L', reference_category: 'clinical_threshold' },
      { lower_bound: 1.26, upper_bound: null, upper_inclusive: false, status: 'CONCERNING', label_en: 'Diabetes threshold (ADA)', label_fr: 'Seuil diabétique (ADA)', unit: 'g/L', reference_category: 'clinical_threshold' },
    ];
  }
  return [
    { lower_bound: null, upper_bound: 3.9, upper_inclusive: false, status: 'ABNORMAL', label_en: 'Low (Hypoglycemia)', label_fr: 'Basse (Hypoglycémie)', unit: 'mmol/L', reference_category: 'clinical_threshold' },
    { lower_bound: 3.9, upper_bound: 5.6, upper_inclusive: false, status: 'FAVORABLE', label_en: 'Normal fasting glucose (ADA)', label_fr: 'Glycémie à jeun normale (ADA)', unit: 'mmol/L', reference_category: 'clinical_threshold' },
    { lower_bound: 5.6, upper_bound: 7.0, upper_inclusive: false, status: 'WATCH', label_en: 'Impaired fasting glucose (Prediabetes)', label_fr: 'Hyperglycémie modérée à jeun (Prédiabète)', unit: 'mmol/L', reference_category: 'clinical_threshold' },
    { lower_bound: 7.0, upper_bound: null, upper_inclusive: false, status: 'CONCERNING', label_en: 'Diabetes threshold (ADA)', label_fr: 'Seuil diabétique (ADA)', unit: 'mmol/L', reference_category: 'clinical_threshold' },
  ];
}

export function getHbA1cBands(unit: string): ReferenceBand[] {
  const u = (unit || '%').trim().toLowerCase();
  if (u.includes('mmol')) {
    return [
      { lower_bound: null, upper_bound: 39, upper_inclusive: false, status: 'FAVORABLE', label_en: 'Normal (ADA)', label_fr: 'Normal (ADA)', unit: 'mmol/mol', reference_category: 'clinical_threshold' },
      { lower_bound: 39, upper_bound: 48, upper_inclusive: false, status: 'WATCH', label_en: 'Prediabetes range (ADA)', label_fr: 'Zone de prédiabète (ADA)', unit: 'mmol/mol', reference_category: 'clinical_threshold' },
      { lower_bound: 48, upper_bound: 64, upper_inclusive: false, status: 'ABNORMAL', label_en: 'Diabetes range (ADA)', label_fr: 'Seuil diabétique (ADA)', unit: 'mmol/mol', reference_category: 'clinical_threshold' },
      { lower_bound: 64, upper_bound: null, upper_inclusive: false, status: 'CONCERNING', label_en: 'Markedly elevated HbA1c', label_fr: 'HbA1c nettement élevée', unit: 'mmol/mol', reference_category: 'clinical_threshold' },
    ];
  }
  return [
    { lower_bound: null, upper_bound: 5.7, upper_inclusive: false, status: 'FAVORABLE', label_en: 'Normal (ADA)', label_fr: 'Normal (ADA)', unit: '%', reference_category: 'clinical_threshold' },
    { lower_bound: 5.7, upper_bound: 6.5, upper_inclusive: false, status: 'WATCH', label_en: 'Prediabetes range (ADA)', label_fr: 'Zone de prédiabète (ADA)', unit: '%', reference_category: 'clinical_threshold' },
    { lower_bound: 6.5, upper_bound: 8.0, upper_inclusive: false, status: 'ABNORMAL', label_en: 'Diabetes range (ADA)', label_fr: 'Seuil diabétique (ADA)', unit: '%', reference_category: 'clinical_threshold' },
    { lower_bound: 8.0, upper_bound: null, upper_inclusive: false, status: 'CONCERNING', label_en: 'Markedly elevated HbA1c', label_fr: 'HbA1c nettement élevée', unit: '%', reference_category: 'clinical_threshold' },
  ];
}

export function getWaistBands(sex: string): ReferenceBand[] {
  if (sex === 'female') {
    return [
      { lower_bound: null, upper_bound: 80, upper_inclusive: false, status: 'FAVORABLE', label_en: 'Favorable (WHO, Female)', label_fr: 'Favorable (OMS, Femme)', unit: 'cm', reference_category: 'clinical_threshold' },
      { lower_bound: 80, upper_bound: 88, upper_inclusive: false, status: 'WATCH', label_en: 'Increased central risk (WHO)', label_fr: 'Risque abdominal augmenté (OMS)', unit: 'cm', reference_category: 'clinical_threshold' },
      { lower_bound: 88, upper_bound: null, upper_inclusive: false, status: 'ABNORMAL', label_en: 'Substantially increased risk (WHO)', label_fr: 'Risque abdominal élevé (OMS)', unit: 'cm', reference_category: 'clinical_threshold' },
    ];
  }
  return [
    { lower_bound: null, upper_bound: 94, upper_inclusive: false, status: 'FAVORABLE', label_en: 'Favorable (WHO, Male)', label_fr: 'Favorable (OMS, Homme)', unit: 'cm', reference_category: 'clinical_threshold' },
    { lower_bound: 94, upper_bound: 102, upper_inclusive: false, status: 'WATCH', label_en: 'Increased central risk (WHO)', label_fr: 'Risque abdominal augmenté (OMS)', unit: 'cm', reference_category: 'clinical_threshold' },
    { lower_bound: 102, upper_bound: null, upper_inclusive: false, status: 'ABNORMAL', label_en: 'Substantially increased risk (WHO)', label_fr: 'Risque abdominal élevé (OMS)', unit: 'cm', reference_category: 'clinical_threshold' },
  ];
}

export function getBodyFatPctBands(sex: string): ReferenceBand[] {
  if (sex === 'female') {
    return [
      { lower_bound: null, upper_bound: 14, upper_inclusive: false, status: 'WATCH', label_en: 'Very low / Essential fat', label_fr: 'Très bas / Graisse essentielle', unit: '%', reference_category: 'clinical_threshold' },
      { lower_bound: 14, upper_bound: 32, upper_inclusive: false, status: 'FAVORABLE', label_en: 'Healthy / Fitness range (Female)', label_fr: 'Zone favorable / Forme (Femme)', unit: '%', reference_category: 'clinical_threshold' },
      { lower_bound: 32, upper_bound: 38, upper_inclusive: false, status: 'WATCH', label_en: 'Elevated adiposity', label_fr: 'Adiposité augmentée', unit: '%', reference_category: 'clinical_threshold' },
      { lower_bound: 38, upper_bound: null, upper_inclusive: false, status: 'ABNORMAL', label_en: 'High adiposity', label_fr: 'Adiposité élevée', unit: '%', reference_category: 'clinical_threshold' },
    ];
  }
  return [
    { lower_bound: null, upper_bound: 6, upper_inclusive: false, status: 'WATCH', label_en: 'Very low / Essential fat', label_fr: 'Très bas / Graisse essentielle', unit: '%', reference_category: 'clinical_threshold' },
    { lower_bound: 6, upper_bound: 22, upper_inclusive: false, status: 'FAVORABLE', label_en: 'Healthy / Fitness range (Male)', label_fr: 'Zone favorable / Forme (Homme)', unit: '%', reference_category: 'clinical_threshold' },
    { lower_bound: 22, upper_bound: 26, upper_inclusive: false, status: 'WATCH', label_en: 'Elevated adiposity', label_fr: 'Adiposité augmentée', unit: '%', reference_category: 'clinical_threshold' },
    { lower_bound: 26, upper_bound: null, upper_inclusive: false, status: 'ABNORMAL', label_en: 'High adiposity', label_fr: 'Adiposité élevée', unit: '%', reference_category: 'clinical_threshold' },
  ];
}

export const SYSTOLIC_BP_BANDS: ReferenceBand[] = [
  { lower_bound: null, upper_bound: 120, upper_inclusive: false, status: 'FAVORABLE', label_en: 'Optimal (ESC/ESH)', label_fr: 'Optimale (ESC/ESH)', unit: 'mmHg', reference_category: 'clinical_threshold' },
  { lower_bound: 120, upper_bound: 130, upper_inclusive: false, status: 'FAVORABLE', label_en: 'Normal (ESC/ESH)', label_fr: 'Normale (ESC/ESH)', unit: 'mmHg', reference_category: 'clinical_threshold' },
  { lower_bound: 130, upper_bound: 140, upper_inclusive: false, status: 'WATCH', label_en: 'High-normal (ESC/ESH)', label_fr: 'Normale-haute (ESC/ESH)', unit: 'mmHg', reference_category: 'clinical_threshold' },
  { lower_bound: 140, upper_bound: 160, upper_inclusive: false, status: 'ABNORMAL', label_en: 'Grade 1 Hypertension', label_fr: 'Hypertension grade 1', unit: 'mmHg', reference_category: 'clinical_threshold' },
  { lower_bound: 160, upper_bound: null, upper_inclusive: false, status: 'CONCERNING', label_en: 'Grade 2+ Hypertension', label_fr: 'Hypertension grade 2+', unit: 'mmHg', reference_category: 'clinical_threshold' },
];

export const RHR_BANDS: ReferenceBand[] = [
  { lower_bound: null, upper_bound: 50, upper_inclusive: false, status: 'WATCH', label_en: 'Low / Athletic bradycardia', label_fr: 'Basse / Bradycardie sportive', unit: 'bpm', reference_category: 'clinical_threshold' },
  { lower_bound: 50, upper_bound: 80, upper_inclusive: true, status: 'FAVORABLE', label_en: 'Favorable resting rate', label_fr: 'Fréquence au repos favorable', unit: 'bpm', reference_category: 'clinical_threshold' },
  { lower_bound: 80, upper_bound: 100, upper_inclusive: true, status: 'WATCH', label_en: 'High-normal resting rate', label_fr: 'Haute-normale (à surveiller)', unit: 'bpm', reference_category: 'clinical_threshold' },
  { lower_bound: 100, upper_bound: null, upper_inclusive: false, status: 'ABNORMAL', label_en: 'Elevated (Tachycardia > 100)', label_fr: 'Élevée (Tachycardie > 100)', unit: 'bpm', reference_category: 'clinical_threshold' },
];

export function getLdlBands(unit: string): ReferenceBand[] {
  const u = (unit || 'mmol/L').trim().toLowerCase();
  if (u === 'mg/dl') {
    return [
      { lower_bound: null, upper_bound: 116, upper_inclusive: false, status: 'FAVORABLE', label_en: 'Optimal (low-risk ESC/EAS)', label_fr: 'Optimal (risque faible ESC/EAS)', unit: 'mg/dL', reference_category: 'clinical_threshold' },
      { lower_bound: 116, upper_bound: 160, upper_inclusive: false, status: 'WATCH', label_en: 'Borderline elevated LDL', label_fr: 'LDL modérément augmenté', unit: 'mg/dL', reference_category: 'clinical_threshold' },
      { lower_bound: 160, upper_bound: 190, upper_inclusive: false, status: 'ABNORMAL', label_en: 'High LDL cholesterol', label_fr: 'LDL élevé', unit: 'mg/dL', reference_category: 'clinical_threshold' },
      { lower_bound: 190, upper_bound: null, upper_inclusive: false, status: 'CONCERNING', label_en: 'Very high LDL cholesterol', label_fr: 'LDL très élevé', unit: 'mg/dL', reference_category: 'clinical_threshold' },
    ];
  }
  if (u === 'g/l') {
    return [
      { lower_bound: null, upper_bound: 1.16, upper_inclusive: false, status: 'FAVORABLE', label_en: 'Optimal (low-risk ESC/EAS)', label_fr: 'Optimal (risque faible ESC/EAS)', unit: 'g/L', reference_category: 'clinical_threshold' },
      { lower_bound: 1.16, upper_bound: 1.6, upper_inclusive: false, status: 'WATCH', label_en: 'Borderline elevated LDL', label_fr: 'LDL modérément augmenté', unit: 'g/L', reference_category: 'clinical_threshold' },
      { lower_bound: 1.6, upper_bound: 1.9, upper_inclusive: false, status: 'ABNORMAL', label_en: 'High LDL cholesterol', label_fr: 'LDL élevé', unit: 'g/L', reference_category: 'clinical_threshold' },
      { lower_bound: 1.9, upper_bound: null, upper_inclusive: false, status: 'CONCERNING', label_en: 'Very high LDL cholesterol', label_fr: 'LDL très élevé', unit: 'g/L', reference_category: 'clinical_threshold' },
    ];
  }
  return [
    { lower_bound: null, upper_bound: 3.0, upper_inclusive: false, status: 'FAVORABLE', label_en: 'Optimal (low-risk ESC/EAS)', label_fr: 'Optimal (risque faible ESC/EAS)', unit: 'mmol/L', reference_category: 'clinical_threshold' },
    { lower_bound: 3.0, upper_bound: 4.1, upper_inclusive: false, status: 'WATCH', label_en: 'Borderline elevated LDL', label_fr: 'LDL modérément augmenté', unit: 'mmol/L', reference_category: 'clinical_threshold' },
    { lower_bound: 4.1, upper_bound: 4.9, upper_inclusive: false, status: 'ABNORMAL', label_en: 'High LDL cholesterol', label_fr: 'LDL élevé', unit: 'mmol/L', reference_category: 'clinical_threshold' },
    { lower_bound: 4.9, upper_bound: null, upper_inclusive: false, status: 'CONCERNING', label_en: 'Very high LDL cholesterol', label_fr: 'LDL très élevé', unit: 'mmol/L', reference_category: 'clinical_threshold' },
  ];
}

export function buildRawIndicatorSnapshot(params: {
  id: string;
  nameEn: string;
  nameFr: string;
  category: string;
  value: number | null;
  unit: string;
  date: string | null;
  bands: ReferenceBand[];
  referenceCitation: string;
  limitationsEn: string;
  limitationsFr: string;
  inputsUsed?: Record<string, unknown>;
  confidence?: IndicatorSnapshotItem['confidence'];
}): IndicatorSnapshotItem {
  const evaluated = evaluateBandStatus(params.value, params.bands);
  return {
    indicator_id: params.id,
    name: params.nameEn,
    name_fr: params.nameFr,
    category: params.category,
    value: params.value,
    unit: params.unit,
    calculable: params.value !== null,
    status: params.bands.length > 0 ? evaluated.status : params.value !== null ? 'FAVORABLE' : 'UNKNOWN',
    status_label_en: params.bands.length > 0 ? evaluated.labelEn : params.value !== null ? 'Measured value' : 'No data',
    status_label_fr: params.bands.length > 0 ? evaluated.labelFr : params.value !== null ? 'Valeur mesurée' : 'Aucune donnée',
    has_validated_threshold: params.bands.length > 0,
    reference_category: params.bands.length > 0 ? 'clinical_threshold' : null,
    reference_bands: params.bands,
    confidence: params.confidence ?? (params.value !== null ? 'HIGH_CONFIDENCE' : 'INSUFFICIENT_DATA'),
    formula: '',
    inputs_used: params.inputsUsed ?? {},
    missing_inputs: [],
    warnings: [],
    explanation_en: '',
    explanation_fr: '',
    scientific_reference: params.referenceCitation,
    reference_id: null,
    limitations: params.limitationsEn,
    limitations_fr: params.limitationsFr,
    observation_date: params.date,
  };
}
