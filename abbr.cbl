       IDENTIFICATION DIVISION.
       PROGRAM-ID. ABBRTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-A        PIC X(06).
       01 WS-N        PIC 9(02).
       PROCEDURE DIVISION.
           MOVE 'RED' TO WS-A.
           IF WS-A = 'BLUE' OR 'RED'
               DISPLAY 'RED OR BLUE'
           END-IF.
           IF WS-A = 'BLUE' OR 'GREEN'
               DISPLAY 'WRONG1'
           ELSE
               DISPLAY 'NOT BLUE OR GREEN'
           END-IF.
           IF WS-A NOT = 'BLUE' AND 'GREEN'
               DISPLAY 'NEITHER BLUE NOR GREEN'
           END-IF.
           IF WS-A NOT = SPACES AND 'BLUE'
               DISPLAY 'NOT SPACES AND NOT BLUE'
           END-IF.
           MOVE 7 TO WS-N.
           IF WS-N = 3 OR 5 OR 7
               DISPLAY 'ONE OF 3 5 7'
           END-IF.
           IF WS-N > 5 AND < 9
               DISPLAY 'BETWEEN 5 AND 9'
           END-IF.
           IF WS-N > 5 AND 9
               DISPLAY 'WRONG2'
           ELSE
               DISPLAY 'NOT ABOVE 9'
           END-IF.
           MOVE SPACES TO WS-A.
           IF WS-A = SPACES OR 'RED'
               DISPLAY 'BLANK OR RED'
           END-IF.
           STOP RUN.