       IDENTIFICATION DIVISION.
       PROGRAM-ID. SIGNTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-A        PIC S9(03).
       01 WS-B        PIC S9(03)V99.
       01 WS-U        PIC 9(03).
       PROCEDURE DIVISION.
           MOVE -5 TO WS-A.
           DISPLAY 'A: ' WS-A.
           MOVE 7 TO WS-A.
           DISPLAY 'A2: ' WS-A.
           MOVE -1234 TO WS-A.
           DISPLAY 'A3: ' WS-A.
           MOVE -12.345 TO WS-B.
           DISPLAY 'B: ' WS-B.
           COMPUTE WS-A = 10 - 30.
           DISPLAY 'A4: ' WS-A.
           IF WS-A < 0
               DISPLAY 'NEG'
           END-IF.
           COMPUTE WS-U = 10 - 30.
           DISPLAY 'U: ' WS-U.
           MULTIPLY -3 BY WS-A.
           DISPLAY 'A5: ' WS-A.
           STOP RUN.