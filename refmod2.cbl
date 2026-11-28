       IDENTIFICATION DIVISION.
       PROGRAM-ID. REFMODREAD.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-DATE         PIC X(10).
       01 WS-YEAR         PIC X(04).
       01 WS-POS          PIC 9(2).
       PROCEDURE DIVISION.
           MOVE '2025-04-29' TO WS-DATE.
           DISPLAY 'MONTH: ' WS-DATE(6:2).
           MOVE WS-DATE(1:4) TO WS-YEAR.
           DISPLAY 'YEAR : ' WS-YEAR.
           MOVE 9 TO WS-POS.
           DISPLAY 'DAY  : ' WS-DATE(WS-POS:2).
           IF WS-DATE(1:2) = '20'
               DISPLAY 'TWENTY'
           END-IF.
           IF WS-DATE(1:2) = '19'
               DISPLAY 'NINETEEN'
           ELSE
               DISPLAY 'NOT NINETEEN'
           END-IF.
           STOP RUN.