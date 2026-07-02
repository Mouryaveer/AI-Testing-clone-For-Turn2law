export type PipelineStep =
  | "classify_issue"
  | "extract_entities"
  | "geocode_location"
  | "retrieve_authorities"
  | "retrieve_legal_rules"
  | "estimate_costs"
  | "compose_guidance"
  | "safety_check";
