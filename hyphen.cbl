       IDENTIFICATION DIVISION.
       PROGRAM-ID. HYPHENTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-DATE         PIC X(10).
       01 WS-A            PIC 9(2).
       01 WS-B            PIC 9(2).
       01 WS-DIFF         PIC S9(3).
       PROCEDURE DIVISION.
           MOVE '2025-04-29' TO WS-DATE.
           IF WS-DATE(5:1) = '-'
               DISPLAY 'DASH OK'
           ELSE
               DISPLAY 'DASH BAD'
           END-IF.
           IF WS-DATE = '2025-04-29'
               DISPLAY 'FULL OK'
           ELSE
               DISPLAY 'FULL BAD'
           END-IF.
           MOVE 50 TO WS-A.
           MOVE 8 TO WS-B.
           COMPUTE WS-DIFF = WS-A - WS-B.
           IF WS-DIFF = 42
               DISPLAY 'MINUS OK'
           ELSE
               DISPLAY 'MINUS BAD'
           END-IF.
           STOP RUN.