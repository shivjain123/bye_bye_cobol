       IDENTIFICATION DIVISION.
       PROGRAM-ID. THENTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-A    PIC 9(3) VALUE 5.
       01 WS-B    PIC X(4) VALUE 'THEN'.
       PROCEDURE DIVISION.
       MAIN-PARA.
           IF WS-A NOT = ZERO THEN
               DISPLAY "A NOT ZERO"
           END-IF.
           IF WS-A > 3 AND WS-A < 9 THEN
               DISPLAY "BETWEEN"
           ELSE
               DISPLAY "WRONG"
           END-IF.
           IF WS-B = 'THEN' THEN
               DISPLAY "B IS THEN"
           END-IF.
           PERFORM UNTIL WS-A = 7
               ADD 1 TO WS-A
           END-PERFORM.
           DISPLAY "A=[" WS-A "]".
           STOP RUN.