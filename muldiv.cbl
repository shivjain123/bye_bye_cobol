       IDENTIFICATION DIVISION.
       PROGRAM-ID. MULDIVTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-A        PIC 9(03).
       01 WS-B        PIC 9(03).
       01 WS-C        PIC 9(05).
       01 WS-Q        PIC 9(03).
       01 WS-AMT      PIC 9(05)V99.
       PROCEDURE DIVISION.
           MOVE 12 TO WS-A.
           MOVE 5 TO WS-B.
           MULTIPLY WS-A BY WS-B.
           DISPLAY 'B: ' WS-B.
           MULTIPLY WS-A BY 7 GIVING WS-C.
           DISPLAY 'C: ' WS-C.
           MOVE 100 TO WS-A.
           DIVIDE 8 INTO WS-A.
           DISPLAY 'A: ' WS-A.
           DIVIDE WS-C BY 9 GIVING WS-Q.
           DISPLAY 'Q: ' WS-Q.
           DIVIDE 10 INTO 25 GIVING WS-AMT.
           DISPLAY 'AMT: ' WS-AMT.
           STOP RUN.