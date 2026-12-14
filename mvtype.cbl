       IDENTIFICATION DIVISION.
       PROGRAM-ID. MVTYPE.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-NUM     PIC 9(4) VALUE 7.
       01 WS-NUM2    PIC 9(5)V99 VALUE 123.45.
       01 WS-YEAR    PIC 9(4) VALUE 2026.
       01 WS-YY      PIC 9(2).
       01 WS-OUT     PIC 9(5).
       01 WS-TXT     PIC X(8).
       01 WS-DATE    PIC X(8).
       01 WS-TXTNUM  PIC X(5).
       PROCEDURE DIVISION.
       MAIN-PARA.
           MOVE '20261214' TO WS-DATE.
           MOVE '00123' TO WS-TXTNUM.
           MOVE WS-NUM TO WS-TXT.
           DISPLAY "A=[" WS-TXT "]".
           MOVE WS-NUM2 TO WS-TXT.
           DISPLAY "B=[" WS-TXT "]".
           MOVE WS-YEAR(3:2) TO WS-YY.
           DISPLAY "C=[" WS-YY "]".
           MOVE WS-DATE TO WS-OUT.
           DISPLAY "D=[" WS-OUT "]".
           MOVE WS-TXTNUM TO WS-OUT.
           DISPLAY "E=[" WS-OUT "]".
           MOVE WS-DATE(5:2) TO WS-YY.
           DISPLAY "F=[" WS-YY "]".
           MOVE 5 TO WS-TXT.
           DISPLAY "G=[" WS-TXT "]".
           MOVE WS-YEAR TO WS-DATE.
           DISPLAY "H=[" WS-DATE "]".
           STOP RUN.