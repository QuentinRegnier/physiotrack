"""Idempotent database seeder for indicator definitions, scientific references, thresholds, and alert rules."""

from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.alerts.combined_rules import COMBINED_RULE_CATALOG
from app.models.alerts import AlertRule
from app.models.scientific import IndicatorDefinition, ReferenceThreshold, ScientificReference
from app.references.registry import SCIENTIFIC_REFERENCES
from app.scientific.registry import ALL_INDICATORS


def seed_scientific_catalogs(db: Session) -> None:
    """Upsert scientific indicators, verified references, thresholds, and combined alert rules."""
    if db.bind is not None and db.bind.dialect.name == "postgresql":
        # Serialize concurrent startup seeding across multiple Uvicorn workers.
        db.execute(text("SELECT pg_advisory_xact_lock(74209184)"))

    for ind in ALL_INDICATORS:
        m = ind.metadata
        obj = db.get(IndicatorDefinition, m.id)
        if obj is None:
            obj = IndicatorDefinition(
                id=m.id,
                name=m.name,
                category=m.category,
                formula=m.formula,
                input_variables=m.input_variables,
                required_units=m.required_units,
                output_unit=m.output_unit,
                applicable_population=m.applicable_population,
                scientific_reference=m.scientific_reference,
                validation_status=m.validation_status,
                limitations=m.limitations,
                calculation_version=m.calculation_version,
                missing_data_requirements=m.missing_data_requirements,
            )
            db.add(obj)

    for ref in SCIENTIFIC_REFERENCES:
        r = db.get(ScientificReference, ref.id)
        if r is None:
            r = ScientificReference(
                id=ref.id,
                indicator_id=ref.indicator_id,
                reference_type=ref.reference_type.value,
                source_organization=ref.source_organization,
                publication_title=ref.publication_title,
                authors=ref.authors,
                publication_year=ref.publication_year,
                doi=ref.doi,
                pmid=ref.pmid,
                url=ref.url,
                evidence_level=ref.evidence_level,
                verification_status=ref.verification_status,
                last_verification_date=ref.last_verification_date,
                applicability_notes=ref.applicability_notes,
            )
            db.add(r)
        db.flush()

        for band in ref.thresholds:
            tb = db.get(ReferenceThreshold, band.id)
            if tb is None:
                db.add(
                    ReferenceThreshold(
                        id=band.id,
                        reference_id=ref.id,
                        indicator_id=band.indicator_id,
                        reference_category=band.reference_category.value,
                        lower_bound=band.lower_bound,
                        upper_bound=band.upper_bound,
                        unit=band.unit,
                        population=band.population,
                        sex=band.sex,
                        age_min=band.age_min,
                        age_max=band.age_max,
                        region=band.region,
                        measurement_method=band.measurement_method,
                        assigned_status=band.assigned_status.value,
                        label_en=band.label_en,
                        label_fr=band.label_fr,
                    )
                )

    for rule in COMBINED_RULE_CATALOG:
        existing = db.get(AlertRule, rule.rule_id)
        if existing is None:
            db.add(
                AlertRule(
                    id=rule.rule_id,
                    name=rule.name,
                    rule_type="combined",
                    required_variables=rule.required_variables,
                    conditions={"summary": rule.conditions_summary},
                    threshold_source=rule.threshold_source,
                    population=rule.population,
                    severity=rule.severity,
                    alert_message_en=rule.alert_message_en,
                    alert_message_fr=rule.alert_message_fr,
                    explanation_en=rule.explanation_en,
                    explanation_fr=rule.explanation_fr,
                    scientific_reference=rule.scientific_reference,
                    evidence_level=rule.evidence_level,
                    limitations=rule.limitations,
                    date_introduced=rule.date_introduced,
                    rule_version=rule.rule_version,
                )
            )

    db.commit()
