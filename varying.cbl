       IDENTIFICATION DIVISION.
       PROGRAM-ID. VARYTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-I        PIC 9(02).
       01 WS-START    PIC 9(02).
       01 WS-STEP     PIC 9(02).
       PROCEDURE DIVISION.
           PERFORM VARYING WS-I FROM 1 BY 1 UNTIL WS-I >= 3
               DISPLAY 'GE ' WS-I
           END-PERFORM.
           PERFORM VARYING WS-I FROM 1 BY 2 UNTIL WS-I = 5
               DISPLAY 'EQ ' WS-I
           END-PERFORM.
           MOVE 10 TO WS-START.
           MOVE 5 TO WS-STEP.
           PERFORM VARYING WS-I FROM WS-START BY WS-STEP UNTIL WS-I > 20
               DISPLAY 'VAR ' WS-I
           END-PERFORM.
           STOP RUN.