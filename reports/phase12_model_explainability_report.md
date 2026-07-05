# Phase 12 — Model Explainability Report

## Objective

Explain why the transaction failure model marks transactions as risky, using global feature importance and transaction-level explanations.

## SHAP Status

SHAP values were generated successfully.

## Top Global Risk Drivers

| feature                               |   importance | business_interpretation                                         |
|:--------------------------------------|-------------:|:----------------------------------------------------------------|
| cod_location_risk_interaction         |    0.0386054 | COD payment behavior increases delivery/payment collection risk |
| is_cod                                |    0.0334483 | COD payment behavior increases delivery/payment collection risk |
| quantity                              |    0.022008  | This feature contributes to the model's risk estimate           |
| region_South                          |    0.0188708 | Location or logistics conditions affect delivery success        |
| multi_quantity_flag                   |    0.0169299 | This feature contributes to the model's risk estimate           |
| logistics_risk_score                  |    0.0164876 | Location or logistics conditions affect delivery success        |
| cod_high_value_interaction            |    0.0157829 | COD payment behavior increases delivery/payment collection risk |
| partner_sla_location_risk_interaction |    0.0149982 | Partner performance or SLA quality affects order success        |
| location_risk_score                   |    0.0145827 | Location or logistics conditions affect delivery success        |
| sla_score                             |    0.0145098 | This feature contributes to the model's risk estimate           |
| customer_risk_profile                 |    0.0134989 | Customer history indicates elevated failure risk                |
| loyalty_tier_Silver                   |    0.0130366 | This feature contributes to the model's risk estimate           |
| partner_failure_rate                  |    0.012365  | Partner performance or SLA quality affects order success        |
| log_transaction_value                 |    0.0118093 | High transaction value increases revenue-at-risk                |
| failure_control_score                 |    0.0115631 | This feature contributes to the model's risk estimate           |

## Sample Transaction-Level Explanations

| transaction_id   |   failure_probability | risk_segment   | top_risk_drivers                                                                                                                                                                                                                                                                                                                                                                                                                    | business_explanation                                                                                        | recommended_action                                           |
|:-----------------|----------------------:|:---------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:------------------------------------------------------------------------------------------------------------|:-------------------------------------------------------------|
| TXN00052697      |              0.844788 | High Risk      | cod_location_risk_interaction=0.636 (COD payment behavior increases delivery/payment collection risk) | is_cod=1.000 (COD payment behavior increases delivery/payment collection risk) | quantity=2.000 (This feature contributes to the model's risk estimate) | region_South=0.000 (Location or logistics conditions affect delivery success) | multi_quantity_flag=1.000 (This feature contributes to the model's risk estimate) | The transaction is prioritized because its strongest drivers indicate elevated operational or payment risk. | Prepaid nudge + customer confirmation + address verification |
| TXN00045717      |              0.844484 | High Risk      | cod_location_risk_interaction=0.135 (COD payment behavior increases delivery/payment collection risk) | is_cod=1.000 (COD payment behavior increases delivery/payment collection risk) | quantity=3.000 (This feature contributes to the model's risk estimate) | region_South=1.000 (Location or logistics conditions affect delivery success) | multi_quantity_flag=1.000 (This feature contributes to the model's risk estimate) | The transaction is prioritized because its strongest drivers indicate elevated operational or payment risk. | Prepaid nudge + customer confirmation + address verification |
| TXN00057306      |              0.832093 | High Risk      | cod_location_risk_interaction=0.465 (COD payment behavior increases delivery/payment collection risk) | is_cod=1.000 (COD payment behavior increases delivery/payment collection risk) | quantity=3.000 (This feature contributes to the model's risk estimate) | region_South=0.000 (Location or logistics conditions affect delivery success) | multi_quantity_flag=1.000 (This feature contributes to the model's risk estimate) | The transaction is prioritized because its strongest drivers indicate elevated operational or payment risk. | Prepaid nudge + customer confirmation + address verification |
| TXN00054094      |              0.831715 | High Risk      | cod_location_risk_interaction=0.439 (COD payment behavior increases delivery/payment collection risk) | is_cod=1.000 (COD payment behavior increases delivery/payment collection risk) | quantity=2.000 (This feature contributes to the model's risk estimate) | region_South=0.000 (Location or logistics conditions affect delivery success) | multi_quantity_flag=1.000 (This feature contributes to the model's risk estimate) | The transaction is prioritized because its strongest drivers indicate elevated operational or payment risk. | Prepaid nudge + customer confirmation + address verification |
| TXN00079119      |              0.831258 | High Risk      | cod_location_risk_interaction=0.000 (COD payment behavior increases delivery/payment collection risk) | is_cod=0.000 (COD payment behavior increases delivery/payment collection risk) | quantity=3.000 (This feature contributes to the model's risk estimate) | region_South=1.000 (Location or logistics conditions affect delivery success) | multi_quantity_flag=1.000 (This feature contributes to the model's risk estimate) | The transaction is prioritized because its strongest drivers indicate elevated operational or payment risk. | Manual review + customer confirmation                        |
| TXN00025676      |              0.830744 | High Risk      | cod_location_risk_interaction=0.414 (COD payment behavior increases delivery/payment collection risk) | is_cod=1.000 (COD payment behavior increases delivery/payment collection risk) | quantity=2.000 (This feature contributes to the model's risk estimate) | region_South=0.000 (Location or logistics conditions affect delivery success) | multi_quantity_flag=1.000 (This feature contributes to the model's risk estimate) | The transaction is prioritized because its strongest drivers indicate elevated operational or payment risk. | Prepaid nudge + customer confirmation + address verification |
| TXN00082033      |              0.828277 | High Risk      | cod_location_risk_interaction=0.445 (COD payment behavior increases delivery/payment collection risk) | is_cod=1.000 (COD payment behavior increases delivery/payment collection risk) | quantity=2.000 (This feature contributes to the model's risk estimate) | region_South=1.000 (Location or logistics conditions affect delivery success) | multi_quantity_flag=1.000 (This feature contributes to the model's risk estimate) | The transaction is prioritized because its strongest drivers indicate elevated operational or payment risk. | Prepaid nudge + customer confirmation + address verification |
| TXN00043193      |              0.827147 | High Risk      | cod_location_risk_interaction=0.403 (COD payment behavior increases delivery/payment collection risk) | is_cod=1.000 (COD payment behavior increases delivery/payment collection risk) | quantity=2.000 (This feature contributes to the model's risk estimate) | region_South=0.000 (Location or logistics conditions affect delivery success) | multi_quantity_flag=1.000 (This feature contributes to the model's risk estimate) | The transaction is prioritized because its strongest drivers indicate elevated operational or payment risk. | Prepaid nudge + customer confirmation + address verification |
| TXN00038465      |              0.823976 | High Risk      | cod_location_risk_interaction=0.427 (COD payment behavior increases delivery/payment collection risk) | is_cod=1.000 (COD payment behavior increases delivery/payment collection risk) | quantity=1.000 (This feature contributes to the model's risk estimate) | region_South=0.000 (Location or logistics conditions affect delivery success) | multi_quantity_flag=0.000 (This feature contributes to the model's risk estimate) | The transaction is prioritized because its strongest drivers indicate elevated operational or payment risk. | Prepaid nudge + customer confirmation + address verification |
| TXN00004774      |              0.823868 | High Risk      | cod_location_risk_interaction=0.618 (COD payment behavior increases delivery/payment collection risk) | is_cod=1.000 (COD payment behavior increases delivery/payment collection risk) | quantity=2.000 (This feature contributes to the model's risk estimate) | region_South=1.000 (Location or logistics conditions affect delivery success) | multi_quantity_flag=1.000 (This feature contributes to the model's risk estimate) | The transaction is prioritized because its strongest drivers indicate elevated operational or payment risk. | Prepaid nudge + customer confirmation + address verification |

## Business Interpretation

The explainability layer helps stakeholders trust the model. Instead of only showing a probability, it shows which business signals influenced risk: payment method, transaction value, customer history, partner health, location/logistics risk, and product/category behavior.

## Files Created

- `data/processed/model_explainability_outputs/global_feature_importance.csv`
- `data/processed/model_explainability_outputs/shap_global_importance.csv` if SHAP succeeds
- `data/processed/model_explainability_outputs/transaction_level_explanations.csv`
- `images/explainability_charts/feature_importance.png`
- `images/explainability_charts/shap_summary.png` if SHAP succeeds