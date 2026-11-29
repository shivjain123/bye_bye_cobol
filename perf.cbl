       IDENTIFICATION DIVISION.
       PROGRAM-ID. PERFTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-COUNT    PIC 9(02).
       01 WS-I        PIC 9(02).
       PROCEDURE DIVISION.
       MAIN-PARA.
           PERFORM SAY-HI 3 TIMES.
           MOVE 0 TO WS-COUNT.
           PERFORM BUMP UNTIL WS-COUNT = 4.
           DISPLAY 'COUNT REACHED 4'.
           PERFORM SHOW-I VARYING WS-I FROM 1 BY 1 UNTIL WS-I > 3.
           PERFORM 2 TIMES
               DISPLAY 'INLINE'
           END-PERFORM.
           PERFORM STEP-A THRU STEP-B 2 TIMES.
           STOP RUN.
       SAY-HI.
           DISPLAY 'HI'.
       BUMP.
           ADD 1 TO WS-COUNT.
       SHOW-I.
           DISPLAY 'I IS ' WS-I.
       STEP-A.
           DISPLAY 'A'.
       STEP-B.
           DISPLAY 'B'.