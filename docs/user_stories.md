# MFG-CP-06 - User Stories and Acceptance Criteria



## F-01: Breakdown Request



**User Story**



As an operator, I want to create a breakdown request with asset and failure details, so that the maintenance team can record and respond to equipment breakdowns.



**Acceptance Criteria**



1. A breakdown request must contain asset_id, reported_by, symptom, safety_impact, production_impact and created_at.

2. The symptom must accept free text up to 500 characters.

3. The safety impact must be one of `none`, `minor` or `major`, and production impact must be one of `none`, `partial` or `line_down`.



## F-02: Priority Matrix



**User Story**



As a maintenance operator, I want the system to calculate breakdown priority using safety impact, production impact and asset criticality, so that breakdowns receive the correct response target.



**Acceptance Criteria**



1. Safety impact `major` or production impact `line_down` must result in P1.

2. Safety impact `minor` or production impact `partial` must result in P2. No safety impact and no production impact must result in P2 for criticality A, otherwise P3.

3. The response targets must be P1 - 30 minutes, P2 - 2 hours, P3 - 8 hours and P4 - 3 working days. Other combinations must result in P4.



## F-03: Work Order Lifecycle



**User Story**



As a maintenance technician, I want to manage work orders through defined statuses and actions, so that maintenance activities can be tracked from assignment to closure.



**Acceptance Criteria**



1. A new work order must move to assigned when a technician is assigned.

2. An assigned work order must move to in_progress when work starts, subject to the required lock-out validation.

3. The supported lifecycle must include `new`, `assigned`, `in_progress`, `waiting_parts`, `completed` and `closed`, with the required actions for each transition.



## F-04: Technician Dispatch



**User Story**



As a maintenance supervisor, I want the system to assign a qualified technician based on skill, shift and workload, so that breakdown work can be handled efficiently.



**Acceptance Criteria**



1. A technician must have the required skill and must be on the current shift to be considered for normal dispatch.

2. Among eligible technicians, the system must prefer the same-zone technician with the fewest open work orders.

3. For a P1 breakdown, an on-call technician with the required skill may be considered when no normal shift candidate is available.



## F-05: Lock-out Tag-out



**User Story**



As a maintenance technician, I want to confirm energy isolation before starting work, so that maintenance activities can be performed safely.



**Acceptance Criteria**



1. Electrical, mechanical and hydraulic assets must require lock-out confirmation before work starts.

2. The technician must set `lock_out_confirmed` to true and provide a lock number.

3. A work order must not start when the required lock-out confirmation or lock number is missing.



## F-06: Repair Record



**User Story**



As a maintenance technician, I want to record repair details and parts used, so that each asset has a traceable maintenance history.



**Acceptance Criteria**



1. Closing a work order must require a cause code from the asset's cause code list and a non-empty action taken description.

2. Downtime must be recorded as a whole number of minutes and must be zero or greater. Root cause text is required for P1 and P2.

3. Parts consumed must reduce available spare stock, and the cost of issued parts must be charged to the relevant work order.



## F-07: Metrics



**User Story**



As a plant manager, I want to view MTTR and repeat failure reports, so that I can monitor equipment reliability and recurring breakdowns.



**Acceptance Criteria**



1. MTTR must be calculated as total downtime minutes divided by the count of closed work orders, for the selected asset class and reporting period.

2. Repeat failures must identify the same asset and same cause code within 30 days.

3. The MTTR report must support asset class and reporting period filtering.



## F-08: SLA Monitoring



**User Story**



As a maintenance supervisor, I want to receive notifications when breakdown work orders miss their response targets, so that delayed maintenance responses can be addressed.



**Acceptance Criteria**



1. A P1 work order that has not started within 30 minutes must generate a supervisor notification.

2. A P2 work order that has not started within its 2-hour response target must generate a supervisor notification.

3. The system must check the applicable response targets using the configured SLA values.


