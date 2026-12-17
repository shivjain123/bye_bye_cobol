       IDENTIFICATION DIVISION.
       PROGRAM-ID. NUMBUF.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-REC.
          05 WS-A     PIC 9(4).
          05 WS-B     PIC S9(3).
          05 WS-C     PIC 9(3)V99.
          05 WS-NAME  PIC X(4).
       01 WS-RAW      REDEFINES WS-REC PIC X(16).
       01 WS-COPY     PIC X(16).
       01 WS-X        PIC 9(4).
       01 WS-SGN      PIC S9(3).
       01 WS-SGN-RAW  REDEFINES WS-SGN PIC X(3).
       01 WS-V        PIC 9(3) VALUE 7.
       01 WS-NV       PIC S9(3) VALUE -12.
       01 WS-NV-RAW   REDEFINES WS-NV PIC X(3).
       PROCEDURE DIVISION.
       MAIN-PARA.
           MOVE 123 TO WS-A.
           MOVE -45 TO WS-B.
           MOVE 678.9 TO WS-C.
           MOVE 'ABCD' TO WS-NAME.
           DISPLAY "A=[" WS-RAW "]".
           MOVE WS-RAW TO WS-COPY.
           MOVE 0 TO WS-A.
           MOVE 0 TO WS-B.
           MOVE 0 TO WS-C.
           MOVE WS-COPY TO WS-RAW.
           MOVE WS-A TO WS-X.
           DISPLAY "B=[" WS-X "]".
           MOVE WS-B TO WS-SGN.
           DISPLAY "C=[" WS-SGN-RAW "]".
           IF WS-B < 0
               DISPLAY "D NEGATIVE"
           END-IF.
           ADD 1 TO WS-X.
           DISPLAY "E=[" WS-X "]".
           MOVE 45 TO WS-SGN.
           DISPLAY "F=[" WS-SGN-RAW "]".
           DISPLAY "G=[" WS-V "] H=[" WS-NV-RAW "]".
           INITIALIZE WS-REC.
           DISPLAY "I=[" WS-RAW "]".
           STOP RUN.