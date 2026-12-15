       IDENTIFICATION DIVISION.
       PROGRAM-ID. COMPTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-BIN     PIC S9(4) COMP.
       01 WS-CNT     PIC 9(4) COMP VALUE 9999.
       01 WS-BIG     PIC 9(10) COMP.
       01 WS-PK      PIC 9(5)V99 COMP-3.
       01 WS-SPK     PIC S9(5)V99 COMP-3.
       01 WS-OUT     PIC 9(5).
       01 WS-ED      PIC ZZ,ZZ9.99.
       PROCEDURE DIVISION.
       MAIN-PARA.
           MOVE 12345 TO WS-BIN.
           MOVE WS-BIN TO WS-OUT.
           DISPLAY "A=[" WS-OUT "]".
           COMPUTE WS-BIN = 0 - 7.
           IF WS-BIN < 0
               DISPLAY "B NEGATIVE"
           END-IF.
           MOVE WS-BIN TO WS-OUT.
           DISPLAY "C=[" WS-OUT "]".
           ADD 1 TO WS-CNT.
           DISPLAY "D=[" WS-CNT "]".
           MOVE 1234567890 TO WS-BIG.
           DISPLAY "E=[" WS-BIG "]".
           MOVE 123.456 TO WS-PK.
           DISPLAY "F=[" WS-PK "]".
           MOVE 9999999.999 TO WS-PK.
           DISPLAY "G=[" WS-PK "]".
           MOVE 123.45 TO WS-PK.
           ADD 1.5 TO WS-PK.
           DISPLAY "H=[" WS-PK "]".
           COMPUTE WS-PK = 10 / 3.
           DISPLAY "I=[" WS-PK "]".
           MOVE 124.95 TO WS-SPK.
           MOVE WS-SPK TO WS-ED.
           DISPLAY "J=[" WS-ED "]".
           COMPUTE WS-SPK = 0 - 5.5.
           IF WS-SPK < 0
               DISPLAY "K NEGATIVE"
           END-IF.
           STOP RUN.