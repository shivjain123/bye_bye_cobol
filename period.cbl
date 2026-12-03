       IDENTIFICATION DIVISION.
       PROGRAM-ID. PERIODTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-A    PIC 9(2) VALUE 5.
       01 WS-B    PIC 9(2) VALUE 0.
       PROCEDURE DIVISION.
       MAIN-PARA.
           IF WS-A > 3
               DISPLAY "A BIG"
               IF WS-A > 4
                   DISPLAY "A BIGGER"
               END-IF
               DISPLAY "STILL INSIDE FIRST".
           DISPLAY "AFTER PERIOD".
           IF WS-A > 9
               DISPLAY "WRONG"
           ELSE
               DISPLAY "A SMALL"
               IF WS-B = 0
                   DISPLAY "B ZERO".
           PERFORM CHECK-PARA.
           DISPLAY "BACK".
           STOP RUN.
       CHECK-PARA.
           IF WS-A = 5
               DISPLAY "FIVE"
               IF WS-B = 0
                   DISPLAY "AND ZERO".