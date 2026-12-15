       IDENTIFICATION DIVISION.
       PROGRAM-ID. COMPBYTE.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-PK       PIC S9(5)V99 COMP-3 VALUE 12345.67.
       01 WS-PK-RAW   REDEFINES WS-PK PIC X(4).
       01 WS-NEG      PIC S9(3) COMP-3.
       01 WS-NEG-RAW  REDEFINES WS-NEG PIC X(2).
       01 WS-UNS      PIC 9(3) COMP-3.
       01 WS-UNS-RAW  REDEFINES WS-UNS PIC X(2).
       01 WS-BIN      PIC S9(4) COMP.
       01 WS-BIN-RAW  REDEFINES WS-BIN PIC X(2).
       01 WS-BIG      PIC 9(9) COMP VALUE 305419896.
       01 WS-BIG-RAW  REDEFINES WS-BIG PIC X(4).
       01 WS-REC.
          05 WS-A     PIC X(3).
          05 WS-B     PIC S9(5)V99 COMP-3.
          05 WS-C     PIC 9(4) COMP.
       01 WS-REC2     PIC X(9).
       01 WS-OUT      PIC 9(5)V99.
       PROCEDURE DIVISION.
       MAIN-PARA.
           IF WS-PK-RAW = X'1234567C'
               DISPLAY "A PACKED OK"
           END-IF.
           MOVE -45 TO WS-NEG.
           IF WS-NEG-RAW = X'045D'
               DISPLAY "B NEGATIVE OK"
           END-IF.
           MOVE 45 TO WS-UNS.
           IF WS-UNS-RAW = X'045F'
               DISPLAY "C UNSIGNED OK"
           END-IF.
           MOVE 258 TO WS-BIN.
           IF WS-BIN-RAW = X'0102'
               DISPLAY "D BINARY OK"
           END-IF.
           COMPUTE WS-BIN = 0 - 2.
           IF WS-BIN-RAW = X'FFFE'
               DISPLAY "E NEGATIVE BINARY OK"
           END-IF.
           IF WS-BIG-RAW = X'12345678'
               DISPLAY "F BIG OK"
           END-IF.
           MOVE 'ABC' TO WS-A.
           MOVE 987.65 TO WS-B.
           MOVE 1000 TO WS-C.
           MOVE WS-REC TO WS-REC2.
           MOVE ZERO TO WS-B.
           MOVE ZERO TO WS-C.
           MOVE WS-REC2 TO WS-REC.
           MOVE WS-B TO WS-OUT.
           DISPLAY "G=[" WS-OUT "]".
           MOVE WS-C TO WS-OUT.
           DISPLAY "H=[" WS-OUT "]".
           STOP RUN.