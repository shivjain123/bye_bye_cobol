       IDENTIFICATION DIVISION.
       PROGRAM-ID. LOWVAL.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-REC.
          05 WS-A   PIC X(4).
          05 WS-B   PIC X(3).
          05 WS-C   PIC X(2).
       PROCEDURE DIVISION.
       MAIN-PARA.
           MOVE 'ABCD' TO WS-A.
           MOVE LOW-VALUES TO WS-REC.
           IF WS-A = LOW-VALUES
               DISPLAY "A IS LOW"
           END-IF.
           IF WS-C = LOW-VALUES AND WS-B = LOW-VALUES
               DISPLAY "B AND C LOW"
           END-IF.
           MOVE HIGH-VALUES TO WS-B.
           IF WS-B = HIGH-VALUES
               DISPLAY "B IS HIGH"
           END-IF.
           IF WS-B NOT = LOW-VALUES
               DISPLAY "B NOT LOW"
           END-IF.
           MOVE SPACES TO WS-A.
           IF WS-A = SPACES
               DISPLAY "A IS SPACES"
           END-IF.
           MOVE ZEROS TO WS-C.
           DISPLAY "C=[" WS-C "]".
           IF WS-A = LOW-VALUES OR WS-A = HIGH-VALUES
               DISPLAY "WRONG"
           ELSE
               DISPLAY "A NEITHER"
           END-IF.
           STOP RUN.