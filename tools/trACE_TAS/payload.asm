.nds
.arm

.definelabel GroundSupervisionExecuteCommonRequest, 0x022F7188
.definelabel GetCoroutineInfo, 0x022E7FB8
.definelabel SetDungeonMode, 0x0204D018
.definelabel SetScenarioScriptVar, 0x0204C618

DUNGEON_DARK_CRATER equ 67 ; :)
DMODE_OPEN_AND_REQUEST equ 0x3
EVENT_S22_14_15 equ 0x19E
SSB_OPCODE_SCREEN_WHITEINALL equ 0xE3
SCRIPT_VAR_SCENARIO_MAIN equ 0x3

; This file will be processed by armips, and should be placed in the same folder as inputify.py.

.create "payload.bin", 0x023A7080
    .org 0x023A7080
        ; Required to safely exit the overlay: ASSUMES 0x23A7080 is the starting address!
        sub r0, pc, #0x1E000 ; should be 0x23
        mov r1, #0x6
        str r1, [r0,#-0x140] ; [0x238ce40] = 0x2388e70, store to 0x2388e70+0xD8
        
        ; mom says it's my turn to write payload code
        push r14
        sub r13,r13,#0x20
        mov r0,r13
        ldr r1,=EVENT_S22_14_15
        bl GetCoroutineInfo
        ldr r0,[r13,#+0x4] ; Coroutine start address
        ; As this Unionall coroutine sets some script variables up, we should just skip one Darkrai cutscene.
        ; Thus, rewrite the first "supervision_ExecuteActingSub" to be "screen_WhiteInAll", which is effectively a no-op.
        mov r1,SSB_OPCODE_SCREEN_WHITEINALL
        strh r1,[r0,#+0xE]
        ldr r0,=EVENT_S22_14_15
        mov r1,#0x0
        bl GroundSupervisionExecuteCommonRequest
        ; Need to also simulate this, as it happens in GETOUT_SCENARIO_DUNGEON
        mov r0,DUNGEON_DARK_CRATER
        mov r1,DMODE_OPEN_AND_REQUEST
        bl SetDungeonMode
        ; oh yeah this too, because the game's entire structure clings to SCENARIO_MAIN like a piece of driftwood
        mov r0,SCRIPT_VAR_SCENARIO_MAIN
        mov r1,#29
        mov r2,#91
        bl SetScenarioScriptVar
        
        ; help mom can you come pick me up it's scary here ;-;
        add r13,r13,#0x20
        pop r15
    .pool
.close
