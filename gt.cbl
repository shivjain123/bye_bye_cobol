       IDENTIFICATION DIVISION.
       PROGRAM-ID. GTTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-N        PIC 9(02).
       01 WS-A        PIC X(04).
       PROCEDURE DIVISION.
           MOVE 7 TO WS-N.
           IF WS-N GREATER THAN 5
               DISPLAY 'GT 5'
           END-IF.
           IF WS-N IS LESS THAN 9
               DISPLAY 'LT 9'
           END-IF.
           IF WS-N IS NOT GREATER THAN 7
               DISPLAY 'NOT GT 7'
           END-IF.
           IF WS-N NOT LESS THAN 8
               DISPLAY 'WRONG'
           ELSE
               DISPLAY 'LESS THAN 8'
           END-IF.
           IF WS-N GREATER THAN OR EQUAL TO 7
               DISPLAY 'GE 7'
           END-IF.
           IF WS-N LESS THAN OR EQUAL TO 6
               DISPLAY 'WRONG2'
           ELSE
               DISPLAY 'NOT LE 6'
           END-IF.
           IF WS-N GREATER THAN 5 AND LESS THAN 9
               DISPLAY 'BETWEEN'
           END-IF.
           IF WS-N IS EQUAL TO 7
               DISPLAY 'EQUAL 7'
           END-IF.
           MOVE 'PEAR' TO WS-A.
           IF WS-A GREATER THAN 'APPLE'
               DISPLAY 'PEAR AFTER APPLE'
           END-IF.
           DISPLAY 'IS GREATER THAN IN TEXT'.
           STOP RUN.