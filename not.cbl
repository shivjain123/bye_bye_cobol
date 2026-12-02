       IDENTIFICATION DIVISION.
       PROGRAM-ID. NOTTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-FLAG     PIC X(01) VALUE 'N'.
          88 FLAG-ON            VALUE 'Y'.
       01 WS-A        PIC 9(02).
       01 WS-NAME     PIC X(05).
       PROCEDURE DIVISION.
           IF NOT FLAG-ON
               DISPLAY 'FLAG IS OFF'
           END-IF.
           SET FLAG-ON TO TRUE.
           IF NOT FLAG-ON
               DISPLAY 'WRONG'
           ELSE
               DISPLAY 'FLAG IS ON'
           END-IF.
           MOVE 7 TO WS-A.
           IF NOT WS-A = 5
               DISPLAY 'A NOT FIVE'
           END-IF.
           IF WS-A NOT > 9
               DISPLAY 'A NOT ABOVE NINE'
           END-IF.
           IF NOT WS-A > 9 AND NOT FLAG-ON
               DISPLAY 'WRONG2'
           ELSE
               DISPLAY 'AND NOT OK'
           END-IF.
           MOVE 'BOB' TO WS-NAME.
           IF NOT WS-NAME = 'ANN'
               DISPLAY 'NAME NOT ANN'
           END-IF.
           IF WS-NAME NOT = 'BOB'
               DISPLAY 'WRONG3'
           ELSE
               DISPLAY 'NAME IS BOB'
           END-IF.
           DISPLAY 'THIS IS NOT A CONDITION'.
           STOP RUN.