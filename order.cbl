       IDENTIFICATION DIVISION.
       PROGRAM-ID. ORDERTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-A        PIC X(05).
       01 WS-B        PIC X(05).
       PROCEDURE DIVISION.
           MOVE 'APPLE' TO WS-A.
           MOVE 'PEAR' TO WS-B.
           IF WS-A < WS-B
               DISPLAY 'A BEFORE B'
           END-IF.
           IF WS-B > 'M'
               DISPLAY 'B AFTER M'
           END-IF.
           IF WS-A >= 'APPLE'
               DISPLAY 'A GE APPLE'
           END-IF.
           IF WS-B > 'PEAR'
               DISPLAY 'WRONG PEAR'
           ELSE
               DISPLAY 'PEAR NOT GREATER'
           END-IF.
           IF WS-A(1:1) <= 'B'
               DISPLAY 'FIRST LETTER OK'
           END-IF.
           STOP RUN.