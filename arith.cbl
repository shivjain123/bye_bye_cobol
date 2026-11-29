       IDENTIFICATION DIVISION.
       PROGRAM-ID. ARITHTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-A        PIC 9(03).
       01 WS-B        PIC 9(03).
       01 WS-C        PIC 9(03).
       01 WS-X        PIC 9(03)V99.
       01 WS-R        PIC 9(03).
       01 WS-NEG      PIC S9(03).
       PROCEDURE DIVISION.
           MOVE 10 TO WS-A.
           MOVE 20 TO WS-B.
           MOVE 0 TO WS-X.
           ADD WS-A WS-B TO 5 GIVING WS-C.
           DISPLAY 'C: ' WS-C.
           ADD 1.5 TO WS-X.
           DISPLAY 'X: ' WS-X.
           ADD WS-A TO WS-B WS-C.
           DISPLAY 'B: ' WS-B.
           DISPLAY 'C2: ' WS-C.
           SUBTRACT WS-A 3 FROM WS-B GIVING WS-R.
           DISPLAY 'R: ' WS-R.
           COMPUTE WS-R = WS-B / 4 * 4.
           DISPLAY 'R2: ' WS-R.
           COMPUTE WS-NEG = WS-A - WS-B.
           IF WS-NEG < 0
               DISPLAY 'NEGATIVE'
           END-IF.
           STOP RUN.