\
(*
    HVDC AAS Lab – introductory one-pump PLC exercise

    SIMULATION ONLY. Not for physical equipment or safety-related use.

    Command register %QW0:
      0 = STOP, 1 = START, 2 = RESET

    Fault-injection register %QW3:
      0 = HEALTHY, 1 = NO RUNNING FEEDBACK, 2 = EQUIPMENT UNAVAILABLE

    Modbus-v4 address assumptions must be checked in the selected editor/runtime.
    QX points are exposed as Modbus coils; QW points as holding registers.
*)

PROGRAM MAIN
VAR
    HMI_P101_Command AT %QW0 : UINT := 0;
    CW_Flow_x10 AT %QW1 : UINT := 0;
    CW_Outlet_Temp_x10 AT %QW2 : UINT := 360;
    HMI_P101_FaultMode AT %QW3 : UINT := 0;

    P101_StartOutput AT %QX0.0 : BOOL := FALSE;
    P101_RunStatus AT %QX0.1 : BOOL := FALSE;
    P101_EquipmentFault AT %QX0.2 : BOOL := FALSE;
    P101_StartFailed AT %QX0.3 : BOOL := FALSE;
    P101_Available AT %QX0.4 : BOOL := TRUE;

    SimulatedRunning : BOOL := FALSE;
    RunFeedbackDelay : TON;
    StartTimeout : TON;
END_VAR

(* Interpret the simulation fault selector. *)
P101_EquipmentFault := (HMI_P101_FaultMode = 2);
P101_Available := NOT P101_EquipmentFault AND NOT P101_StartFailed;

(* Operator command handling. *)
IF HMI_P101_Command = 0 THEN
    P101_StartOutput := FALSE;
    SimulatedRunning := FALSE;

ELSIF HMI_P101_Command = 1 THEN
    IF P101_Available THEN
        P101_StartOutput := TRUE;
    ELSE
        P101_StartOutput := FALSE;
    END_IF;

ELSIF HMI_P101_Command = 2 THEN
    IF HMI_P101_FaultMode = 0 THEN
        P101_StartFailed := FALSE;
        P101_StartOutput := FALSE;
        SimulatedRunning := FALSE;
        HMI_P101_Command := 0;
    END_IF;
END_IF;

(* Simulate equipment feedback separately from the start output. *)
RunFeedbackDelay(
    IN := P101_StartOutput AND (HMI_P101_FaultMode = 0),
    PT := T#1s
);

IF RunFeedbackDelay.Q THEN
    SimulatedRunning := TRUE;
END_IF;

IF NOT P101_StartOutput OR (HMI_P101_FaultMode <> 0) THEN
    SimulatedRunning := FALSE;
END_IF;

(* If output is on but feedback is missing, time out and latch a failure. *)
StartTimeout(
    IN := P101_StartOutput AND NOT SimulatedRunning,
    PT := T#5s
);

IF StartTimeout.Q THEN
    P101_StartFailed := TRUE;
    P101_StartOutput := FALSE;
    SimulatedRunning := FALSE;
END_IF;

(* Publish process values for the training HMI. Values are x10 scaled. *)
P101_RunStatus := SimulatedRunning;
P101_Available := NOT P101_EquipmentFault AND NOT P101_StartFailed;

IF P101_RunStatus THEN
    CW_Flow_x10 := 850;          (* 85.0 m3/h *)
    CW_Outlet_Temp_x10 := 325;   (* 32.5 degC *)
ELSE
    CW_Flow_x10 := 0;
    CW_Outlet_Temp_x10 := 360;   (* 36.0 degC *)
END_IF;

END_PROGRAM
