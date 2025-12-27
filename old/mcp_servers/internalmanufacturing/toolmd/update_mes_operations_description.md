# update_mes_operations

Manage and update Manufacturing Execution System (MES) operations for production orders and lines.

    This tool enables a manufacturing agent to:
    - Track production progress for specific orders and lines
    - Expedite or reprioritize orders (including cost and schedule impact)
    - Update or optimize operation sequences for production lines or cells
    - Release orders to the production floor
    - Update order or operation status
    - Schedule or reschedule production, including changeover planning
    - Log equipment issues for maintenance follow-up

    Parameters:
    - action (str, REQUIRED): The MES operation to perform. Must be one of:
        * "query_progress" - Retrieve detailed progress for a production or sales order. Requires `order` or `line_id`.
        * "update_priority" - Change the priority of an order (e.g., expedite). Requires `order` and optionally `priority` ("normal", "high", "critical").
        * "update_sequence" - Update the operation sequence for a production line. Requires `line_id` and `operation_sequence`.
        * "optimize_sequence" - Optimize the operation sequence for a line/cell. Requires `line_id` and optionally `optimization_criteria`, `constraints`.
        * "release_order" - Release an order to the production floor. Requires `order`.
        * "update_status" - Update the status of an order or operation. Requires `order` or `line_id` and `status`.
        * "update_schedule" - Update or reschedule the production schedule for a line. Requires `line_id` and optionally `scheduled_start`, `product`, `order_id`.
        * "log_equipment_issue" - Log an equipment issue for maintenance. Requires `equipment` (e.g., "lathe").

    - order (str, optional): Production or sales order number (e.g., "PO-892734", "SO-445821"). Required for most order-specific actions.
    - line_id (str, optional): Production line or cell identifier (e.g., "LINE-03", "CELL-A", "CNC-BAY-2"). Required for line/cell actions.
    - operation_sequence (list of dict, optional): New sequence of operations for the line (used with "update_sequence").

    Additional Parameters:
    - priority (str, optional): Order priority. One of: "normal", "high", "critical". Used with "update_priority".
    - status (str, optional): New status for the order or operation (used with "update_status").
    - estimated_completion (str, optional): Updated estimated completion time (ISO format).
    - scheduled_start (str, optional): Scheduled start time for production (ISO format, used with "update_schedule").
    - product (str, optional): Product SKU or identifier (used with "update_schedule").
    - order_id (str, optional): Alternate order identifier (used with "update_schedule").
    - optimization_criteria (list, optional): Criteria for sequence optimization (used with "optimize_sequence").
    - constraints (list, optional): Constraints for sequence optimization (used with "optimize_sequence").
    - equipment (str, optional): Equipment identifier for issue logging (used with "log_equipment_issue").

    Returns:
    - For "query_progress": Current operation, completion %, ETA, EDI status, and tracking info.
    - For "update_priority": Confirmation, schedule/expedite impact, drum-buffer analysis, EDI update status.
    - For "update_sequence"/"optimize_sequence": Updated or optimized sequence, changeover reduction, operator/material/tooling readiness, constraints applied.
    - For "update_schedule": Updated schedule, changeover steps, supervisor confirmation, change log ID.
    - For "release_order" and "update_status": Confirmation and updated status.
    - For "log_equipment_issue": Issue logging status, required info, and next action.
    - For all actions: Returns a status and relevant details for the MES operation.

    Example usage:
    - action="query_progress", order="PO-892734"
    - action="update_priority", order="PO-892734", priority="critical"
    - action="update_sequence", line_id="LINE-03", operation_sequence=[...]
    - action="optimize_sequence", line_id="CELL-A", optimization_criteria=[...], constraints=[...]
    - action="update_schedule", line_id="LINE-01", scheduled_start="2025-01-15T10:30:00Z"
    - action="log_equipment_issue", equipment="lathe"
